"""CH27b: DR4 triple-screen fetch. For every component star of the
CH27 sample, ask Gaia DR4: (a) does it have an astrometric
acceleration solution (nss_acceleration_astro)? (b) rv_renormalised_gof
and ruwe. Chunked IN-list siege, 2 streams, until-complete."""
import numpy as np, urllib.request, urllib.parse, time, sys, os
from astropy.io import fits

TAP = "https://gea.esac.esa.int/tap-server/tap/sync"

# rebuild the CH27 selection to get the source_ids
mg_t, ms_t = [], []
for line in open("eem_table.txt"):
    c = line.split()
    if len(c) < 31 or not c[0].endswith("V") or line.startswith("#"):
        continue
    try:
        mg = float(c[13]); msun = float(c[30])
    except ValueError:
        continue
    mg_t.append(mg); ms_t.append(msun)
mg_t = np.array(mg_t); ms_t = np.array(ms_t)
o = np.argsort(mg_t); mg_t, ms_t = mg_t[o], ms_t[o]
k = (mg_t > 2) & (mg_t < 16); mg_t, ms_t = mg_t[k], ms_t[k]

hdu = fits.open("wb_catalog.fits.gz", memmap=False)
d = hdu[1].data
cols = {c.name.lower(): c.name for c in hdu[1].columns}
def col(*names):
    for n in names:
        if n.lower() in cols:
            return np.asarray(d[cols[n.lower()]], dtype=float)
    raise KeyError(names)
par1, par2 = col("parallax1"), col("parallax2")
g1, g2 = col("phot_g_mean_mag1"), col("phot_g_mean_mag2")
rchance = col("R_chance_align")
try:
    s_au = col("sep_au")
except KeyError:
    s_au = col("pairdistance")*3600.0*(1000.0/par1)
ruwe1, ruwe2 = col("ruwe1"), col("ruwe2")
btype = d[cols["binary_type"]]
is_msms = np.char.strip(btype.astype(str)) == "MSMS"
pmra1, pmra2 = col("pmra1"), col("pmra2")
pmde1, pmde2 = col("pmdec1"), col("pmdec2")
epmra1, epmra2 = col("pmra_error1"), col("pmra_error2")
epmde1, epmde2 = col("pmdec_error1"), col("pmdec_error2")
dist = 1000.0/par1
MG1 = g1 + 5*np.log10(par1) - 10
MG2 = g2 + 5*np.log10(par2) - 10
m1 = 10**np.interp(MG1, mg_t, np.log10(ms_t))
m2 = 10**np.interp(MG2, mg_t, np.log10(ms_t))
dmu = np.sqrt((pmra1-pmra2)**2 + (pmde1-pmde2)**2)
sdv = 4.74047e-3*dist*np.sqrt(((pmra1-pmra2)**2*(epmra1**2+epmra2**2)
      + (pmde1-pmde2)**2*(epmde1**2+epmde2**2))/np.maximum(dmu,1e-12)**2)
sel = (rchance < 0.1) & (dist < 200) & is_msms \
    & (MG1 > 4) & (MG1 < 14) & (MG2 > 4) & (MG2 < 14) \
    & (par1 > 0) & (par2 > 0) & (sdv < 0.2) & (s_au > 50) \
    & (ruwe1 < 1.2) & (ruwe2 < 1.2)

sid1 = np.asarray(d[cols["source_id1"]], dtype=np.int64)[sel]
sid2 = np.asarray(d[cols["source_id2"]], dtype=np.int64)[sel]
ids = np.unique(np.concatenate([sid1, sid2]))
np.save("ch27b_ids.npy", ids)
print(f"unique component stars: {len(ids)}", flush=True)

OUT = "ch27b_flags.tsv"
done = set()
if os.path.exists(OUT):
    for line in open(OUT):
        try: done.add(int(line.split("\t")[0]))
        except ValueError: pass
print(f"already fetched: {len(done)}", flush=True)

CH = 400
chunks = [ids[i:i+CH] for i in range(0, len(ids), CH)]
f = open(OUT, "a")
for ci, chunk in enumerate(chunks):
    if all(int(s) in done for s in chunk):
        continue
    inlist = ",".join(str(s) for s in chunk)
    q = (f"SELECT g.source_id, g.ruwe, g.rv_renormalised_gof, "
         f"n.source_id AS acc_id "
         f"FROM gaiadr4.gaia_source AS g "
         f"LEFT JOIN gaiadr4.nss_acceleration_astro AS n "
         f"ON g.source_id = n.source_id "
         f"WHERE g.source_id IN ({inlist})")
    data = urllib.parse.urlencode({"REQUEST": "doQuery", "LANG": "ADQL",
                                   "FORMAT": "csv", "QUERY": q}).encode()
    for attempt in range(8):
        try:
            r = urllib.request.urlopen(urllib.request.Request(TAP, data=data),
                                       timeout=180)
            txt = r.read().decode()
            lines = txt.strip().split("\n")[1:]
            for L in lines:
                p = L.split(",")
                acc = 1 if (len(p) > 3 and p[3].strip() not in ("", "null")) else 0
                gof = p[2].strip() if p[2].strip() not in ("", "null") else "nan"
                ru = p[1].strip() if p[1].strip() not in ("", "null") else "nan"
                f.write(f"{p[0]}\t{ru}\t{gof}\t{acc}\n")
            f.flush()
            break
        except Exception as ex:
            body = ""
            if hasattr(ex, "read"):
                try: body = ex.read().decode()[:3000]
                except Exception: pass
            print(f"chunk {ci} attempt {attempt}: {ex} {body[:300]}", flush=True)
            time.sleep(10 + 20*attempt)
    if ci % 10 == 0:
        print(f"chunk {ci}/{len(chunks)}", flush=True)
f.close()
n = sum(1 for _ in open(OUT))
print(f"DONE rows={n}", flush=True)
