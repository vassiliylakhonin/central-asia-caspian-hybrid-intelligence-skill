#!/usr/bin/env python3
"""Optional Mapzen/AWS Terrarium fetch for a new case. The renderer itself remains offline."""

import argparse
import io
import math
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

from render import MAP_W, MAP_H, read_json, validate


def tile(lon, lat, zoom):
    count = 2**zoom
    return (
        (lon + 180) / 360 * count,
        (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * count,
    )


def make_relief(spec, zoom, output):
    validate(spec)
    west, south, east, north = spec['map']['extent']
    x0,y0=tile(west,north,zoom); x1,y1=tile(east,south,zoom)
    left,top,right,bottom=map(math.floor,(x0,y0,x1,y1))
    count=(right-left+1)*(bottom-top+1)
    if not 1<=count<=48:
        raise ValueError(f'Extent and zoom would request {count} tiles; use a lower zoom (48 max)')
    coords=[(x,y) for x in range(left,right+1) for y in range(top,bottom+1)]
    mosaic=np.zeros(((bottom-top+1)*256,(right-left+1)*256),np.float32)

    def load(item):
        x,y=item
        url=f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{zoom}/{x}/{y}.png'
        raw=subprocess.run(['curl','--fail','--silent','--show-error','--max-time','20','--retry','1',
                            '--retry-max-time','25',url],check=True,capture_output=True,timeout=45).stdout
        if len(raw)>1_000_000:
            raise ValueError('Unexpectedly large elevation tile')
        with Image.open(io.BytesIO(raw)) as tile_image:
            if tile_image.size!=(256,256):
                raise ValueError('Unexpected elevation tile size')
            rgb=np.array(tile_image.convert('RGB'),dtype=np.float32)
        value=rgb[:,:,0]*256+rgb[:,:,1]+rgb[:,:,2]/256-32768
        return x,y,value

    with ThreadPoolExecutor(max_workers=6) as pool:
        for x,y,z in pool.map(load,coords):
            ix,iy=(x-left)*256,(y-top)*256
            mosaic[iy:iy+256,ix:ix+256]=z
    sample=Image.fromarray(mosaic).transform((MAP_W,MAP_H),Image.Transform.AFFINE,
        ((x1-x0)*256/MAP_W,0,(x0-left)*256,0,(y1-y0)*256/MAP_H,(y0-top)*256),
        Image.Resampling.BILINEAR)
    source=np.asarray(sample)
    yd,xd=np.gradient(source)
    high=np.clip((source-550)/2300,0,1)
    shade=np.clip(np.rint(128+16*np.tanh((xd+yd)*.075)-22*high),0,255).astype('uint8')
    output.parent.mkdir(parents=True,exist_ok=True)
    Image.fromarray(shade).save(output,optimize=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case',type=Path)
    parser.add_argument('-o','--output',type=Path,required=True)
    parser.add_argument('--zoom',type=int,choices=range(5,13),default=11)
    args=parser.parse_args()
    try:
        make_relief(read_json(args.case),args.zoom,args.output)
    except (OSError, ValueError, subprocess.SubprocessError) as e:
        parser.exit(2, f'Cannot prepare terrain: {e}. Omit relief to render with flat fills.\n')
    print(args.output)


if __name__=='__main__':
    main()
