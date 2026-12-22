"""Como se ve el suelo despejado alrededor de La Serena, hora por hora, en infrarrojo.

La pagina reconoce una nube porque esta mas fria que el suelo de ese punto a esa hora.
Aqui se calcula ese suelo: se bajan las fotos de la banda 13 de GOES-19 de la ultima
semana, una cada media hora, y para cada punto y hora se toma casi lo mas tibio que se
vio (percentil 88). Cambia con la estacion, por eso hay que rehacerlo de vez en cuando.

Salida: fondo.png, 24 cuadros de 101x101 uno debajo del otro (hora UTC 0 a 23), en
gris: valor = grados C + 100; 0 = sin dato (raya de costa o frontera).

Uso: python tools/fondo.py [carpeta con fotos ya bajadas]
"""
import datetime as dt, io, math, os, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image

URL = 'https://cdn.star.nesdis.noaa.gov/GOES19/ABI/SECTOR/ssa/13/%s_GOES19-ABI-ssa-13-1800x1080.jpg'
LAT, LON, N, KM, DIAS = -29.907, -71.254, 101, 6, 7
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')


def pixel(lat, lon):                     # misma geometria que geoScan() de la pagina
    a, b, h = 6378137, 6356752.31414, 42164160
    phi, lam = math.radians(lat), math.radians(lon + 75)
    pc = math.atan(b*b/(a*a)*math.tan(phi)); cp = math.cos(pc)
    rc = b/math.sqrt(1-((a*a-b*b)/(a*a))*cp*cp)
    sx, sy, sz = h-rc*cp*math.cos(lam), -rc*cp*math.sin(lam), rc*math.sin(pc)
    return (472.9+math.asin(-sy/math.sqrt(sx*sx+sy*sy+sz*sz))/.000112,
            -329.8-math.atan(sz/sx)/.000112)


G = np.array([[pixel(LAT-(j-50)*KM/110.57, LON+(i-50)*KM/(111.32*math.cos(math.radians(LAT))))
               for i in range(N)] for j in range(N)])
XI, YI = np.floor(G[..., 0]+.5).astype(int), np.floor(G[..., 1]+.5).astype(int)
X0, Y0 = XI.min()-2, YI.min()-2
CAJA = (X0, Y0, XI.max()+4, YI.max()+4)


def tabla():
    c = np.array(Image.open(os.path.join(RAIZ, 'escala-ir.png')).convert('RGB'))[6].astype(int)
    t = np.interp(np.arange(len(c)), [2, 91, 180, 268.75, 357.5, 446.25], [-110, -59, -20, 6, 31, 57])
    gris = (abs(c[:, 0]-c[:, 1]) < 10) & (abs(c[:, 1]-c[:, 2]) < 10) & (t < -33)
    c, t = c[~gris], t[~gris]
    q = np.stack(np.meshgrid(*[np.arange(32)*8+4]*3, indexing='ij'), -1).reshape(-1, 3)
    return t[np.array([((c-p)**2).sum(1).argmin() for p in q])]


def temperatura(img, lut):               # recorte RGB -> grilla de 101x101 en grados
    a = np.array(img).astype(int); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    raya = (abs(r-g) < 14) & (abs(g-b) < 14) & (r >= 190); p = np.pad(raya, 1); an = np.zeros_like(raya)
    for dy in range(3):
        for dx in range(3):
            an |= p[dy:dy+raya.shape[0], dx:dx+raya.shape[1]]
    t = lut[(r//8)*1024+(g//8)*32+b//8].astype(float); t[an] = np.nan
    s = np.stack([t[YI-Y0+d, XI-X0+e] for d in (0, 1) for e in (0, 1)])
    n = (~np.isnan(s)).sum(0)
    return np.where(n > 0, np.nansum(s, 0)/np.maximum(n, 1), np.nan)


def baja(d):
    try:
        q = urllib.request.Request(URL % d.strftime('%Y%j%H%M'), headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(q, timeout=30) as f:
            return d, Image.open(io.BytesIO(f.read())).convert('RGB').crop(CAJA)
    except Exception:
        return d, None


def main():
    if len(sys.argv) > 1:                # recortes de prueba guardados con origen (468,327)
        fotos = [(dt.datetime.strptime(f[:11], '%Y%j%H%M'),
                  Image.open(os.path.join(sys.argv[1], f)).crop((X0-468, Y0-327, CAJA[2]-468, CAJA[3]-327)))
                 for f in sorted(os.listdir(sys.argv[1]))]
    else:
        fin = dt.datetime.now(dt.timezone.utc).replace(tzinfo=None, minute=0, second=0, microsecond=0)
        with ThreadPoolExecutor(4) as ex:
            fotos = list(ex.map(baja, [fin-dt.timedelta(minutes=30*k) for k in range(2, 48*DIAS+2)]))
    lut = tabla()
    ok = [(d.hour+d.minute/60, temperatura(i, lut)) for d, i in fotos if i is not None]
    print(len(ok), 'fotos')
    if len(ok) < 200:
        sys.exit('muy pocas fotos: se deja el fondo anterior')
    h, T = np.array([x[0] for x in ok]), np.array([x[1] for x in ok])
    mala = np.isnan(T).mean(0) > .05; m2 = mala.copy()
    m2[1:] |= mala[:-1]; m2[:-1] |= mala[1:]; m2[:, 1:] |= mala[:, :-1]; m2[:, :-1] |= mala[:, 1:]
    T[np.isnan(T)] = -90
    P = np.stack([np.percentile(T[np.abs((h-u+12) % 24-12) <= .5], 88, axis=0) for u in range(24)])
    P = np.clip(np.round(P+100), 1, 255); P[:, m2] = 0
    Image.fromarray(P.reshape(24*N, N).astype(np.uint8)).save(os.path.join(RAIZ, 'fondo.png'), optimize=True)
    print('La Serena por hora:', (P[:, 50, 50]-100).astype(int).tolist(), 'sin dato', m2.mean().round(3))


if __name__ == '__main__':
    main()
