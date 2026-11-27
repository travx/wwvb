import numpy as np, trimesh, manifold3d as m3
from manifold3d import Manifold, CrossSection

# ---- v2: Pi rotated 180 deg (SD card at the RIGHT end), bay on the RIGHT ----
wall=2.5; floor_t=2.5; pi_x=85; pi_y=56; hdx=58; hdy=49; hoff=3.5
so_h=6; so_d=6; screw_d=2.3; margin=2.5; ant_zone=16; rod_d=12; rod_len=70
saddle_sp=48; saddle_h=12; bay_w=28; inner_h=27; rabbet=2; lid_t=3; rim_h=3; rim_t=2
drv_x=22; drv_y=18; fit=0.3
in_x=pi_x+2*margin+bay_w; in_y=pi_y+2*margin+ant_zone; out_x=in_x+2*wall; out_y=in_y+2*wall
out_h=floor_t+inner_h+rabbet
pi_ox=wall+margin                 # Pi board starts right after the LEFT wall
pi_oy=wall+margin+ant_zone        # behind the antenna strip
bay_x=wall+margin+pi_x+margin     # bay begins right of the Pi
# connector centres measured from the SD-card end of a Pi 2B (which is now the RIGHT end of the board)
usb_mu=10.6; hdmi=32.0; audio=53.5     # along the long edge, from SD end

def box(x,y,z,at=(0,0,0)): return Manifold.cube([x,y,z]).translate(list(at))
def cyl(d,h,at=(0,0,0),seg=48): return Manifold.cylinder(h,d/2,d/2,seg).translate(list(at))
def rbox(x,y,z,r=3):
    cs=CrossSection.square([x-2*r,y-2*r]).offset(r,m3.JoinType.Round,circular_segments=32).translate([r,r])
    return Manifold.extrude(cs,z)
def saddle():
    s=box(6,ant_zone,saddle_h+rod_d/2+2,(-3,-ant_zone/2,0))
    hole=Manifold.cylinder(8,rod_d/2,rod_d/2,48).rotate([0,90,0]).translate([-4,0,saddle_h+rod_d/2])
    return s-hole-box(8,rod_d,rod_d,(-4,-rod_d/2,saddle_h+rod_d/2))

def base():
    b=rbox(out_x,out_y,out_h)
    b-=box(in_x,in_y,inner_h+rabbet+1,(wall,wall,floor_t))
    b-=box(in_x+2*rabbet,in_y+2*rabbet,rabbet+1,(wall-rabbet,wall-rabbet,floor_t+inner_h))
    # BACK wall: audio / HDMI / micro-USB (board flipped, so distances come from the right end)
    x0=pi_ox+pi_x-audio-6; x1=pi_ox+pi_x-usb_mu+6
    b-=box(x1-x0,wall+2,20,(x0,out_y-wall-1,floor_t+so_h-1))
    # LEFT wall: USB x2 + Ethernet
    b-=box(wall+2,pi_y+2,21,(-1,pi_oy-1,floor_t+so_h-1))
    for i in range(6): b-=box(4,pi_y-16,floor_t+2,(pi_ox+12+i*11,pi_oy+8,-1))   # floor vents
    b-=box(16,wall+2,5,(out_x/2-8,-1,out_h-4))                                   # finger notch, front
    # standoffs: holes are 3.5 and 61.5 mm from the SD end = from the RIGHT end of the board
    for dx in (pi_x-hoff, pi_x-hoff-hdx):
        for dy in (hoff, hoff+hdy):
            x=pi_ox+dx; y=pi_oy+dy
            b+=cyl(so_d,so_h,(x,y,floor_t))-cyl(screw_d,so_h+1,(x,y,floor_t))
    for sx in (out_x/2-saddle_sp/2,out_x/2+saddle_sp/2):
        b+=saddle().translate([sx,wall+ant_zone/2,floor_t])
    for sx in (out_x/2-rod_len/2-2,out_x/2+rod_len/2):
        b+=box(2,ant_zone,saddle_h+rod_d/2+2,(sx,wall,floor_t))
    pad=box(drv_x+3,drv_y+3,3)-box(drv_x,drv_y,3,(1.5,1.5,1.5))
    b+=pad.translate([bay_x+1.5,pi_oy+(pi_y-drv_y)/2,floor_t])
    return b

def to_tm(m):
    mesh=m.to_mesh()
    return trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:,:3],faces=np.asarray(mesh.tri_verts),process=True)
B=to_tm(base()); B.export('/mnt/user-data/outputs/wwvb_case_base_v2.stl')
print(B.bounds, B.is_watertight, 'pi x',pi_ox,pi_ox+pi_x,'bay',bay_x, 'back cutout',pi_ox+pi_x-audio-6, pi_ox+pi_x-usb_mu+6)
