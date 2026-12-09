#!/usr/bin/env python3
"""Render a source-backed, north-up editorial map from local inputs. No network calls."""

import argparse
import json
import math
import re
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

from PIL import Image, ImageChops, ImageDraw, ImageFont, PngImagePlugin

W, H, MAP_W, MAP_H = 1080, 1350, 952, 601
PALETTE = {'paper': '#f7f2e8', 'ink': '#1e2c2d', 'muted': '#4f605a', 'line': '#c8cbc0',
           'white': '#fffbf2', 'road': '#a44429', 'rail': '#216257', 'other': '#445c79'}
FONTS = {
    'serif': ('P052-Roman.otf', 'DejaVuSerif.ttf'),
    'sans': ('DejaVuSans.ttf',),
    'bold': ('DejaVuSans-Bold.ttf',),
}


def font(size, role='sans'):
    for name in FONTS[role]:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default(size=size)


def read_json(path):
    if path.stat().st_size > 2_000_000:
        raise ValueError('Input JSON exceeds 2 MB')
    return json.loads(path.read_text(encoding='utf-8'))


def local_asset(spec_path, ref):
    base = spec_path.resolve().parent
    p = (base / ref).resolve()
    if base not in p.parents or not p.is_file():
        raise ValueError(f'Asset must exist inside the case folder: {ref}')
    return p


def has_source(value):
    if not isinstance(value, str):
        return False
    p = urlsplit(value)
    return p.scheme == 'https' and bool(p.hostname) and not (p.username or p.password)


def number(value):
    return type(value) in (float, int) and math.isfinite(value)


def finite_pair(values):
    return isinstance(values, list) and len(values) == 2 and all(map(number, values))


def projection(bbox):
    if not (isinstance(bbox, list) and len(bbox) == 4 and all(map(number, bbox))):
        raise ValueError('Extent must be [west, south, east, north]')
    west, south, east, north = bbox
    if not (-180 <= west < east <= 180 and -80 <= south < north <= 80):
        raise ValueError('Invalid local extent or antimeridian crossing')

    def merc(lat):
        return math.asinh(math.tan(math.radians(lat)))

    xscale = MAP_W / (east-west)
    ny, sy = merc(north), merc(south)
    # The frame should be nearly conformal at centre; do not stretch unrelated geographic extents.
    ratio = math.radians(east-west) / (ny-sy)
    if not 1.45 <= ratio <= 1.72:
        raise ValueError('Adjust map extent to the roughly 1.58:1 map frame')
    return lambda lon, lat: ((lon-west)*xscale, (ny-merc(lat))/(ny-sy)*MAP_H)


def validate(spec):
    if spec.get('version') != 1:
        raise ValueError('Unsupported map spec version')
    if not (isinstance(spec.get('title'), list) and len(spec['title']) == 2):
        raise ValueError('Provide a two-line title')
    date.fromisoformat(spec['edition_date'])
    years = spec['periods']
    if not (len(years) == 2 and all(type(y) is int for y in years) and 1900 <= years[0] < years[1]):
        raise ValueError('Provide two ordered measurement years')
    if not has_source(spec.get('case_url')) or not spec.get('limits'):
        raise ValueError('Include limitations and a public case URL')
    m = spec['map']
    p = projection(m['extent'])
    if not m.get('geography_sources') or not all(map(has_source, m['geography_sources'])):
        raise ValueError('Geography provenance is required')
    marks = spec['markers']
    if not isinstance(marks, list) or not 1 <= len(marks) <= 3:
        raise ValueError('Use one to three markers per card')
    seen = set()
    for mark in marks:
        if mark['kind'] not in ('road','rail','other') or not finite_pair(mark.get('coordinate')):
            raise ValueError('Invalid marker kind or coordinates')
        x,y = p(*mark['coordinate'])
        if not (12 < x < MAP_W-12 and 12 < y < MAP_H-12):
            raise ValueError(f'Marker outside the visible extent: {mark["name"]}')
        if mark['name'] in seen:
            raise ValueError('Duplicate marker name')
        seen.add(mark['name'])
        if (not finite_pair(mark.get('values')) or any(v < 0 for v in mark['values'])
                or len(mark.get('sources', [])) != 2 or not all(map(has_source, mark['sources']))):
            raise ValueError('Two finite nonnegative observations and sources are required')
        if not mark.get('coordinate_sources') or not all(map(has_source, mark['coordinate_sources'])):
            raise ValueError('A coordinate source is required for each marker')
        if 'position' in mark and (not finite_pair(mark['position']) or not all(0 <= v <= 1 for v in mark['position'])):
            raise ValueError('Callout position is a normalized x,y pair')
    return p


def text(draw, xy, value, size, role='sans', fill=None, anchor='lt', **kwargs):
    draw.text(xy, value, font=font(size, role), fill=fill or PALETTE['ink'], anchor=anchor, **kwargs)


def fit(draw, xy, value, size, width, role='sans', fill=None, anchor='lt', minimum=16):
    while size > minimum and font(size, role).getlength(value) > width:
        size -= 1
    if font(size, role).getlength(value) > width:
        raise ValueError(f'Text cannot fit: {value}')
    text(draw, xy, value, size, role, fill, anchor)


def tracked(draw, xy, value, size, spacing=3):
    x,y = xy
    for c in value:
        text(draw,(x,y),c,size,'bold')
        x += font(size,'bold').getlength(c)+spacing


def marker(draw,x,y,kind,outline=False):
    c=PALETTE[kind]
    if outline:
        draw.ellipse((x-15,y-15,x+15,y+15),fill=PALETTE['white'])
    if kind == 'rail':
        draw.rounded_rectangle((x-10,y-10,x+10,y+10),radius=3,fill=c)
    elif kind == 'other':
        draw.polygon([(x,y-11),(x+11,y),(x,y+11),(x-11,y)],fill=c)
    else:
        draw.ellipse((x-10,y-10,x+10,y+10),fill=c)


def geometry(path, p):
    geo=read_json(path)
    if geo.get('type') != 'FeatureCollection' or len(geo.get('features',[])) > 100:
        raise ValueError('Provide a local GeoJSON FeatureCollection with up to 100 features')
    land, lines = [], []
    for f in geo['features']:
        k=f['geometry']; prop=f.get('properties',{})
        if prop.get('role')=='land' and k['type']=='Polygon' and len(k['coordinates'])==1:
            fill=prop.get('fill','#ede8cf')
            if not re.fullmatch(r'#[a-fA-F0-9]{6}',fill):
                raise ValueError('Land fill must be a six-digit hex color')
            land.append(([p(*c) for c in k['coordinates'][0]],fill))
        elif prop.get('role') in ('boundary','context_line') and k['type']=='LineString':
            lines.append(([p(*c) for c in k['coordinates']],prop['role']))
        else:
            raise ValueError('Supported features: a single-ring land Polygon or a boundary/context LineString')
    return land,lines


def render(spec_path, output):
    spec=read_json(spec_path)
    p=validate(spec)
    map_spec=spec['map']
    base=Image.new('RGB',(W,H),PALETTE['paper'])
    d=ImageDraw.Draw(base)
    d.rectangle((0,0,W,13),fill='#1e3631')
    tracked(d,(64,50),spec['brand'].upper(),24,3.6)
    fit(d,(1016,50),spec['edition'].upper(),22,320,'bold',PALETTE['muted'],'rt')
    for y,words in zip((94,175),spec['title']):
        fit(d,(62,y),words,77,955,'serif',minimum=48)
    fit(d,(65,267),spec['subtitle'],25,952,fill=PALETTE['muted'])

    mm=Image.new('RGB',(MAP_W,MAP_H),'#e8e8dc')
    md=ImageDraw.Draw(mm)
    land,lines = geometry(local_asset(spec_path,map_spec['features']),p)
    for poly,fill in land:
        md.polygon(poly,fill=fill)
    if map_spec.get('relief'):
        asset=local_asset(spec_path,map_spec['relief'])
        with Image.open(asset) as source:
            if source.size != (MAP_W,MAP_H):
                raise ValueError('Relief must match the 952x601 map frame')
            relief=source.convert('L')
        mm=ImageChops.add(mm,Image.merge('RGB',(relief,relief,relief)),offset=-128)
        md=ImageDraw.Draw(mm)
    for points,role in lines:
        md.line(points,fill='#66756c' if role=='boundary' else '#8b9b95',width=3,joint='curve')
    for place in map_spec.get('names',[]):
        x,y=p(*place['coordinate'])
        if place['kind']=='locality':
            md.ellipse((x-4,y-4,x+4,y+4),fill='#48574e')
            text(md,(x+12,y-8),place['text'],21,fill='#41544b',stroke_width=2,stroke_fill='#f0eee1')
        else:
            text(md,(x,y),place['text'],24,'bold','#4d6156',stroke_width=2,stroke_fill='#f0eee1')

    boxes=[]
    for ix,m in enumerate(spec['markers']):
        x,y=p(*m['coordinate']); c=PALETTE[m['kind']]
        label_width=max(font(29,'bold').getlength(m['name']),font(17,'bold').getlength(m['map_label'].upper()))+34
        if label_width>285:
            raise ValueError('Use a shorter map callout')
        prop=m.get('position') or [(0.08,0.18),(0.64,0.35),(0.15,0.66)][ix]
        lx,ly=prop[0]*MAP_W,prop[1]*MAP_H
        if lx+label_width>MAP_W-12 or ly+68>MAP_H-12:
            raise ValueError(f'Callout outside the map: {m["name"]}')
        r=(lx,ly,lx+label_width,ly+68)
        if any(max(r[0],q[0])<min(r[2],q[2]) and max(r[1],q[1])<min(r[3],q[3]) for q in boxes):
            raise ValueError('Map callouts overlap')
        boxes.append(r)
        end=(lx+label_width if lx<x else lx,ly+25)
        coords=[(x,y),((x+end[0])/2,y+(end[1]-y)*.35),end]
        md.line(coords,fill='#faf8ed',width=7,joint='curve')
        md.line(coords,fill=c,width=3,joint='curve')
        marker(md,x,y,m['kind'],outline=True)
        md.rounded_rectangle(r,radius=9,fill='#fffaf0',outline='#c3c7b7')
        text(md,(lx+15,ly+8),m['name'],29,'bold')
        text(md,(lx+15,ly+42),m['map_label'].upper(),17,'bold',c)

    west,south,east,north=map_spec['extent']; mid=(south+north)/2
    km_per_lon=111.195*math.cos(math.radians(mid))
    available_km=(east-west)*km_per_lon*.27
    scale=next((z for z in (1000,500,200,100,50,20,10,5,2,1,.5,.2,.1) if z<=available_km),None)
    if scale:
        span=MAP_W*scale/((east-west)*km_per_lon)
        sx,sy=29,MAP_H-34
        md.rounded_rectangle((15,MAP_H-65,43+span,MAP_H-16),radius=6,fill='#fffaf0')
        md.line([(sx,sy),(sx+span,sy)],fill=PALETTE['ink'],width=3)
        for tx in (sx,sx+span):
            md.line([(tx,sy-4),(tx,sy+3)],fill=PALETTE['ink'],width=2)
        text(md,(sx+span/2,sy-18),f'{scale:g} km',17,'bold',anchor='mt')
    nx=MAP_W-39
    md.line([(nx,60),(nx,31)],fill=PALETTE['ink'],width=2)
    md.polygon([(nx,26),(nx-7,39),(nx+7,39)],fill=PALETTE['ink'])
    text(md,(nx,13),'N',17,'bold',anchor='mt')

    base.paste(mm,(64,315));d=ImageDraw.Draw(base)
    d.rectangle((64,315,1016,916),outline='#acb5a9',width=2)
    start_y=942; count=len(spec['markers']); gap=30
    width=(952-gap*(count-1))/count
    labels=f'{spec["periods"][0]} → {spec["periods"][1]}'
    for ix,m in enumerate(spec['markers']):
        x=64+ix*(width+gap)
        c=PALETTE[m['kind']];a,b=m['values'];unit=spec['unit']
        d.rounded_rectangle((x,start_y,x+width,start_y+166),radius=15,fill=PALETTE['white'],outline=PALETTE['line'],width=2)
        marker(d,x+33,start_y+31,m['kind'])
        mode=m['mode'].upper()
        mode_w=font(16,'bold').getlength(mode)
        fit(d,(x+55,start_y+19),m['name'],27,width-91-mode_w,'bold')
        text(d,(x+width-19,start_y+21),mode,16,'bold',PALETTE['muted'],'rt')
        fit(d,(x+23,start_y+62),f'{a:.1f} → {b:.1f} {unit}',51,width-46,'bold',c,minimum=26)
        text(d,(x+25,start_y+129),labels,20,'bold',PALETTE['muted'])
        text(d,(x+width-22,start_y+129),f'{b-a:+.1f} {unit}'.replace('-', '−'),22,'bold',c,'rt')

    d.line([(64,1128),(1016,1128)],fill=PALETTE['line'],width=2)
    tracked(d,(64,1147),'READ THE FIGURES',19,2.6)
    y=1179
    for limit in spec['limits']:
        words=limit.split();row=''
        for w in words:
            q=(row+' '+w).strip()
            if row and font(22).getlength(q)>952:
                text(d,(64,y),row,22,fill=PALETTE['muted'])
                y+=27;row=w
            else:row=q
        if row:text(d,(64,y),row,22,fill=PALETTE['muted']);y+=27
    if y>1273:raise ValueError('Keep the caveats short enough to fit the card')
    fit(d,(64,1279),spec['attribution'],17,952,'bold',PALETTE['muted'])
    fit(d,(64,1308),spec['byline'],18,770,'bold')
    text(d,(1016,1308),date.fromisoformat(spec['edition_date']).strftime('%b %Y'),18,'bold',PALETTE['muted'],'rt')
    meta=PngImagePlugin.PngInfo()
    meta.add_text('Title',' '.join(spec['title']))
    meta.add_text('Author',spec['byline'])
    meta.add_text('Sources', ' | '.join(dict.fromkeys([spec['case_url'],*map_spec['geography_sources'],
        *(s for m in spec['markers'] for s in [*m['sources'],*m['coordinate_sources']]) ])))
    meta.add_text('Description', ' '.join(spec['limits']))
    output.parent.mkdir(parents=True,exist_ok=True)
    base.save(output,pnginfo=meta,optimize=True)
    return output


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case',type=Path)
    parser.add_argument('--output','-o',type=Path,required=True)
    args=parser.parse_args()
    try:
        print(render(args.case,args.output))
    except (OSError,KeyError,TypeError,ValueError) as e:
        parser.exit(2,f'Cannot render map: {e}\n')


if __name__=='__main__':
    main()
