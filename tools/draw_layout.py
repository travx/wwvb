import asyncio, pathlib
S=7  # px per mm
OX,OY=60,120   # svg origin of case corner (0,0) = front-left; y grows toward back (we flip so front is at bottom)
out_x,out_y=123,82
def X(mm): return OX+mm*S
def Y(mm): return OY+(out_y-mm)*S   # flip: front wall (mm 0) at bottom
def rect(x0,y0,x1,y1,fill,stroke="none",rx=0,extra=""):
    return f'<rect x="{X(x0)}" y="{Y(y1)}" width="{(x1-x0)*S}" height="{(y1-y0)*S}" fill="{fill}" stroke="{stroke}" rx="{rx}" {extra}/>'
def txt(xmm,ymm,t,size=12,fill="#111",anchor="middle",w="normal"):
    return f'<text x="{X(xmm)}" y="{Y(ymm)}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{w}">{t}</text>'

wall=2.5; bay_w=28; margin=2.5; ant=16
pi_ox=wall+margin; pi_oy=wall+margin+ant; bay_x=wall+margin+85+margin   # v2: 5, 21, 92.5
g=""
g+=rect(0,0,out_x,out_y,"#d8d8d8","#555",6)                  # case outline
g+=rect(wall,wall,out_x-wall,out_y-wall,"#f3f3f3")           # cavity
# antenna strip
g+=rect(wall,wall,out_x-wall,wall+ant,"#fde9c9")
for sx in (out_x/2-24,out_x/2+24): g+=rect(sx-3,wall,sx+3,wall+ant,"#c99a55")
for sx in (out_x/2-37,out_x/2+35): g+=rect(sx,wall,sx+2,wall+ant,"#c99a55")
# rod
g+=rect(out_x/2-30,wall+ant/2-4,out_x/2+30,wall+ant/2+4,"#555",rx=4)
g+=rect(out_x/2-10,wall+ant/2-5,out_x/2+10,wall+ant/2+5,"#b87333")
g+=txt(out_x/2,wall+ant/2-1.3,"ferrite rod — coil in the middle",10,"#fff")
# bay + DRV pad
g+=rect(bay_x,wall+ant,out_x-wall,out_y-wall,"#e8e0f0")
g+=rect(bay_x+1.5,pi_oy+(56-18)/2,bay_x+26.5,pi_oy+(56-18)/2+21,"#cfc0e0","#6b4a90")
g+=rect(bay_x+3,pi_oy+19+1.5,bay_x+25,pi_oy+19+1.5+18,"#5a2d82")
g+=txt(bay_x+14,pi_oy+19+12,"DRV",10,"#fff"); g+=txt(bay_x+14,pi_oy+19+7,"8833",10,"#fff")
# Pi
g+=rect(pi_ox,pi_oy,pi_ox+85,pi_oy+56,"#1f6b3a","#0f3d20",2)
for dx in (23.5,81.5):
    for dy in (3.5,52.5):
        g+=f'<circle cx="{X(pi_ox+dx)}" cy="{Y(pi_oy+dy)}" r="{2.5*S}" fill="#c9a227" stroke="#333"/>'
# header: along the FRONT edge of the Pi (y = pi_oy+1..pi_oy+6), from x=pi_ox+7 to +58
hy0=pi_oy+1; hy1=pi_oy+6; hx0=pi_ox+85-7-51; p1=hx0+51-1.3   # pin 1 at the RIGHT end
g+=rect(hx0,hy0,hx0+51,hy1,"#111")
g+=txt(hx0-2,hy0+2,"40-pin header, pin 1 at the bay end ▶",9,"#cfe8d6","end")
g+=f'<circle cx="{X(hx0+1.3)}" cy="{Y(hy0+1.3)}" r="4" fill="#f0a000"/>'   # pin1 bottom-left? pin1 is inner row (toward board) -> toward back = higher y
# Actually with header along the front edge, inner row (odd) is the row farther from the edge => higher y
g=g.replace(f'<circle cx="{X(hx0+1.3)}" cy="{Y(hy0+1.3)}" r="4" fill="#f0a000"/>',"")
g+=f'<circle cx="{X(p1)}" cy="{Y(hy0+3.8)}" r="4" fill="#f0a000"/><circle cx="{X(p1)}" cy="{Y(hy0+1.3)}" r="4" fill="#e03030"/>'
g+=f'<circle cx="{X(p1-5)}" cy="{Y(hy0+1.3)}" r="4" fill="#222"/><circle cx="{X(p1-7.6)}" cy="{Y(hy0+3.8)}" r="4" fill="#1e6fd6"/><circle cx="{X(p1-10.1)}" cy="{Y(hy0+3.8)}" r="4" fill="#222"/>'
g+=txt(pi_ox+42.5,pi_oy+30,"Raspberry Pi 2 B",14,"#cfe8d6")
g+=txt(pi_ox+42.5,pi_oy+24,"this end toward the bay  ▶  SD card",10,"#cfe8d6")
g+=txt(pi_ox+42.5,pi_oy+49,"micro-USB · HDMI · audio  ▲ face the back wall",10,"#cfe8d6")
g+=txt(pi_ox+42.5,pi_oy+44,"◀ left wall: USB ×2 · Ethernet",10,"#cfe8d6")
# SD card marker
g+=rect(pi_ox+83,pi_oy+20,pi_ox+87,pi_oy+36,"#333")
# wires: header pins -> DRV (left), coil -> DRV
def path(d,col): return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>'
w=""
bx=bay_x+3   # DRV left edge
w+=path(f'M{X(p1)} {Y(hy0+1.3)} V {Y(hy0-1.5)} H {X(bay_x-1.5)} V {Y(pi_oy+19+12)} H {X(bx)}',"#e03030")
w+=path(f'M{X(p1-5)} {Y(hy0+1.3)} V {Y(hy0-2.5)} H {X(bay_x-0.5)} V {Y(pi_oy+19+9)} H {X(bx)}',"#222")
w+=path(f'M{X(p1)} {Y(hy0+3.8)} V {Y(hy1+1.5)} H {X(bay_x-2.5)} V {Y(pi_oy+19+15)} H {X(bx)}',"#f0a000")
w+=path(f'M{X(p1-7.6)} {Y(hy0+3.8)} V {Y(hy1+2.5)} H {X(bay_x-3.5)} V {Y(pi_oy+19+6)} H {X(bx)}',"#1e6fd6")
w+=path(f'M{X(p1-10.1)} {Y(hy0+3.8)} V {Y(hy1+3.5)} H {X(bay_x-4.5)} V {Y(pi_oy+19+3)} H {X(bx)}',"#222")
w+=path(f'M{X(out_x/2+10)} {Y(wall+ant/2+3)} H {X(out_x-10)} V {Y(pi_oy+19+10)}',"#2a9d4a")
w+=path(f'M{X(out_x/2+10)} {Y(wall+ant/2-3)} H {X(out_x-8)} V {Y(pi_oy+19+8)}',"#2a9d4a")
# labels around
lab=""
lab+=txt(out_x/2,-3,"FRONT — antenna strip, finger notch; watches sit on the lid above this edge",12,"#333")
lab+=txt(out_x/2,out_y+1.5,"BACK WALL — slot for micro-USB power, HDMI, audio",12,"#333")
lab+=f'<text x="{X(out_x)+10}" y="{Y(pi_oy+28)}" font-size="12" fill="#333" transform="rotate(90 {X(out_x)+10} {Y(pi_oy+28)})" text-anchor="middle">RIGHT — side bay with DRV8833 pad</text>'
lab+=f'<text x="{X(0)-10}" y="{Y(out_y/2)}" font-size="12" fill="#333" transform="rotate(-90 {X(0)-10} {Y(out_y/2)})" text-anchor="middle">LEFT WALL — USB ×2 (Wi-Fi dongle) · Ethernet</text>'

steps=[
("1","Ferrite rod first.","Lay it in the two saddles along the front wall, coil centered, between the end stops. Dab of hot glue on each saddle (on the bare ferrite, not the winding). Route the two coil leads right along the front wall into the bay."),
("2","DRV8833 in the bay.","Foam tape or hot glue it into the 22 × 18 mm pad, pins facing the Pi. Plug the two coil leads onto AOUT1/AOUT2."),
("3","Pi on the standoffs.","SD-card end toward the bay (right), GPIO header along the FRONT edge — that puts micro-USB/HDMI in the back-wall slot and USB/Ethernet in the left-wall opening. Four M2.5 screws."),
("4","Five jumpers.","Pins 1/2/6/7/9 are the first five positions at the SD end of the header — the end right next to the bay — so the jumpers are short. Run them under the header overhang into the bay."),
("5","Dongle, card, power.","Wi-Fi dongle in a USB port, microSD in, micro-USB power through the back slot. Lid on; watches on the lid with 12 o'clock toward the front edge."),
]
sy=Y(0)+60
st=""
for k,(n,h,b) in enumerate(steps):
    y=sy+k*58
    st+=f'<circle cx="{OX+10}" cy="{y-5}" r="11" fill="#1b3a6b"/><text x="{OX+10}" y="{y-1}" font-size="12" fill="#fff" text-anchor="middle" font-weight="bold">{n}</text>'
    st+=f'<text x="{OX+30}" y="{y}" font-size="13" font-weight="bold">{h}</text>'
    # wrap body ~ 120 chars
    words=b.split(); lines=[]; cur=""
    for wd in words:
        if len(cur)+len(wd)>125: lines.append(cur); cur=wd
        else: cur=(cur+" "+wd).strip()
    lines.append(cur)
    for j,l in enumerate(lines): st+=f'<text x="{OX+30}" y="{y+17+j*16}" font-size="12" fill="#333">{l}</text>'

W=X(out_x)+60; H=sy+len(steps)*58+10
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">
<rect width="{W}" height="{H}" fill="#fff"/>
<text x="{OX}" y="40" font-size="22" font-weight="bold">Case layout v2 — looking down into the base, lid off</text>
<text x="{OX}" y="62" font-size="13" fill="#555">To scale: 123 × 82 mm. Front wall at the bottom of the drawing.</text>
{g}{w}{lab}{st}
</svg>'''
pathlib.Path('layout.html').write_text(f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>body{{margin:0}}</style></head><body>{svg}</body></html>')
from playwright.async_api import async_playwright
async def m():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':int(W),'height':int(H)},device_scale_factor=2)
    await pg.goto(pathlib.Path('layout.html').resolve().as_uri()); await pg.wait_for_timeout(200)
    await pg.screenshot(path='/mnt/user-data/outputs/WWVB_Case_Layout_v2.png'); await b.close()
asyncio.run(m()); print('ok',W,H)
