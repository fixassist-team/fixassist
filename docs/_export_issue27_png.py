"""Export PNGs from the SVG primitives produced by _build_issue27_diagrams.py.

Uses Pillow and an installed Arial font for full Vietnamese glyph support.
The editable draw.io and SVG share the same graph and coordinates.
"""
import argparse
from pathlib import Path
import re
import math
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent


def export(name, font_dir, scale):
    root = ET.parse(str(HERE / (name + '.svg'))).getroot()
    width, height = float(root.attrib['width']), float(root.attrib['height'])
    canvas = Image.new('RGB', (round(width * scale), round(height * scale)), 'white')
    draw = ImageDraw.Draw(canvas)
    fonts = {}

    def number(node, key, default=0):
        return float(node.attrib.get(key, default))

    def xy(values):
        return [round(float(v) * scale) for v in values]

    def points(value):
        return [tuple(xy(pair.split(','))) for pair in value.split()]

    for node in root:
        kind = node.tag.split('}')[-1]
        fill = node.attrib.get('fill')
        fill = None if fill == 'none' else fill
        stroke = node.attrib.get('stroke')
        line_width = max(1, round(number(node, 'stroke-width', 1) * scale))
        if kind == 'rect':
            if node.attrib.get('width') == '100%':
                continue
            x, y = number(node,'x'), number(node,'y')
            box = xy([x,y,x+number(node,'width'),y+number(node,'height')])
            radius = round(number(node,'rx')*scale)
            if radius:
                x0,y0,x1,y1 = box
                curve = []
                for cx,cy,start in [(x1-radius,y0+radius,-90),(x1-radius,y1-radius,0),
                                    (x0+radius,y1-radius,90),(x0+radius,y0+radius,180)]:
                    for angle in range(start,start+91,5):
                        radians = math.radians(angle)
                        curve.append((round(cx+radius*math.cos(radians)),round(cy+radius*math.sin(radians))))
                if fill:
                    draw.polygon(curve,fill=fill)
                if stroke:
                    draw.line(curve+[curve[0]],fill=stroke,width=line_width)
            else:
                draw.rectangle(box, fill=fill, outline=stroke, width=line_width)
        elif kind == 'ellipse':
            cx, cy, rx, ry = [number(node,k) for k in ['cx','cy','rx','ry']]
            draw.ellipse(xy([cx-rx,cy-ry,cx+rx,cy+ry]),fill=fill,outline=stroke,width=line_width)
        elif kind in ('polygon','polyline'):
            pts = points(node.attrib['points'])
            if kind == 'polygon':
                draw.polygon(pts,fill=fill)
            else:
                draw.line(pts,fill=stroke,width=line_width)
        elif kind == 'path':
            # Generated SVG uses only M/L/Z and a horizontal h lane divider.
            tokens = re.findall(r'[MLhZ]|-?\d+(?:\.\d+)?',node.attrib['d'])
            pts, i = [], 0
            while i < len(tokens):
                command = tokens[i]
                i += 1
                if command in ('M','L'):
                    pts.append((float(tokens[i]),float(tokens[i+1])))
                    i += 2
                elif command == 'h':
                    pts.append((pts[-1][0]+float(tokens[i]),pts[-1][1]))
                    i += 1
                elif command == 'Z':
                    pts.append(pts[0])
                else:
                    raise ValueError('Unsupported SVG path token: '+command)
            pts = [tuple(xy(p)) for p in pts]
            if fill and fill != 'none':
                draw.polygon(pts,fill=fill)
            if stroke:
                draw.line(pts,fill=stroke,width=line_width)
        elif kind == 'text':
            size = round(number(node,'font-size',15)*scale)
            bold = node.attrib.get('font-weight') == 'bold'
            key = size,bold
            if key not in fonts:
                fonts[key] = ImageFont.truetype(str(font_dir / ('arialbd.ttf' if bold else 'arial.ttf')), size)
            font = fonts[key]
            baseline = number(node,'y')
            for span in node:
                baseline += number(span,'dy')
                text = span.text or ''
                x,y = xy([number(span,'x'),baseline])
                if node.attrib.get('text-anchor') == 'middle':
                    x -= font.getsize(text)[0]/2
                y -= font.getmetrics()[0]
                draw.text((round(x),y),text,font=font,fill=node.attrib.get('fill','#172033'))
        elif kind != 'defs':
            raise ValueError('Unsupported SVG primitive: '+kind)
    out = HERE / (name+'.png')
    canvas.save(str(out),dpi=(192,192))
    print('%s: %dx%d, Vietnamese Arial font' % (out.name,canvas.width,canvas.height))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--font-dir',type=Path,default=Path('C:/Windows/Fonts'))
    parser.add_argument('--scale',type=float,default=2)
    args = parser.parse_args()
    for name in ['asis','tobe']:
        export(name,args.font_dir,args.scale)
