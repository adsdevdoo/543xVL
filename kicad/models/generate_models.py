"""Generate simplified SOJ-40, PLCC-32 and JS102011SAQN visual models, in KiCad VRML units.

Package illustrations only: not manufacturer-qualified mechanical envelopes.
All dimensions below are mm; VRML coordinates are divided by 2.54 for KiCad.
No third-party mesh is embedded. Licensed with this hardware project.
"""
from pathlib import Path
import math

ROOT = Path(__file__).resolve().parent
BLACK = (0.065, 0.070, 0.078)
METAL = (0.68, 0.70, 0.73)
MARK = (0.16, 0.17, 0.18)


def mesh(vertices, faces, color):
    points = ', '.join(' '.join(f'{v / 2.54:.6f}' for v in p) for p in vertices)
    indices = ', '.join(' '.join(map(str, f)) + ' -1' for f in faces)
    rgb = ' '.join(map(str, color))
    return ('Shape { appearance Appearance { material Material { '
            f'diffuseColor {rgb} specularColor 0.25 0.25 0.25 shininess 0.25 '
            '} } geometry IndexedFaceSet { solid FALSE '
            f'coord Coordinate {{ point [ {points} ] }} coordIndex [ {indices} ] '
            '} }\n')


def prism(poly, z0, z1, color):
    n = len(poly)
    vertices = [(x,y,z) for z in (z0,z1) for x,y in poly]
    faces = [list(reversed(range(n))), list(range(n,2*n))]
    faces += [[i,(i+1)%n,(i+1)%n+n,i+n] for i in range(n)]
    return mesh(vertices,faces,color)


def body(x,y,w,h,z0,z1):
    b = 0.35
    poly = [(x-w/2+b,y-h/2),(x+w/2-b,y-h/2),(x+w/2,y-h/2+b),
            (x+w/2,y+h/2-b),(x+w/2-b,y+h/2),(x-w/2+b,y+h/2),
            (x-w/2,y+h/2-b),(x-w/2,y-h/2+b)]
    return prism(poly,z0,z1,BLACK)


def box(x,y,z,w,h,t,color):
    return prism([(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2)],
                 z-t/2,z+t/2,color)


def soj():
    parts = [body(-.635,-.127,26.1,10.2,.7,4.0)]
    # J-shaped leads, extruded along the pin width.
    yz = [(5.0,2.6),(5.6,2.6),(5.6,.6),(5.25,.1),(4.8,.1),
          (4.8,.4),(5.1,.4),(5.3,.7),(5.3,2.3),(5.0,2.3)]
    n = len(yz)
    for side in (-1,1):
        for pin in range(20):
            x = -12.7 + 1.27*pin
            verts = [(xx,-.127+side*y,z) for xx in (x-.20,x+.20) for y,z in yz]
            faces = [list(range(n)),list(reversed(range(n,2*n)))]
            faces += [[i,(i+1)%n,(i+1)%n+n,i+n] for i in range(n)]
            parts.append(mesh(verts,faces,METAL))
    parts.append(box(-12.0,-3.7,4.01,.9,.9,.02,MARK))
    return ''.join(parts)


def plcc():
    parts = [body(0,0,11.4,14.0,.6,4.2)]
    for side in (-1,1):
        for n in range(9):
            y = (n-4)*1.27
            parts += [box(side*5.9,y,1.5,.35,.45,2.6,METAL),
                      box(side*5.45,y,.25,1.2,.45,.3,METAL)]
        for n in range(7):
            x = (n-3)*1.27
            parts += [box(x,side*7.2,1.5,.45,.35,2.6,METAL),
                      box(x,side*6.75,.25,.45,1.2,.3,METAL)]
    parts.append(box(-4.3,5.5,4.21,.8,.8,.02,MARK))
    return ''.join(parts)


def slide_switch():
    # C&K JS datasheet 8 Apr 2022, PDF page 5. Simplified nominal envelope:
    # 9 x 3.6 mm body, 3.5 mm height, 2 mm actuator projection, 6.8 mm peg span.
    # VRML Y is the opposite of PCB Y. Slider position is illustrative only.
    parts=[box(0,0,1.9,9,3.6,3.2,BLACK),box(0,0,3.48,8.8,3.4,.08,METAL),
           box(-1.25,-2.8,2.1,1.5,2,1.0,BLACK)]
    for x in [-2.5,0,2.5]:
        parts += [box(x,2.55,.15,.6,1.7,.3,METAL),box(x,1.75,.55,.6,.3,1.0,METAL)]
    for x in [-3.4,3.4]:
        points=[(x+.4*math.cos(i*math.pi/8),.4*math.sin(i*math.pi/8)) for i in range(16)]
        parts.append(prism(points,-.8,.3,BLACK))
    return ''.join(parts)


if __name__ == '__main__':
    for name, content in [('SOJ-40',soj()),('PLCC-32',plcc()),('JS102011SAQN',slide_switch())]:
        (ROOT / (name+'.wrl')).write_text('#VRML V2.0 utf8\n# Simplified visual model; see generate_models.py\n'+content,
                                         encoding='ascii',newline='\n')
