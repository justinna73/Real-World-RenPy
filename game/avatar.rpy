init python:
    def rw_avatar(p, face=1):
        x,y,side=(208,140,424)
        rect=tuple(round(n*rw_factor) for n in (x,y,side,side))
        portrait=Crop(rect,rw_portrait(p,face,True))
        size=(256,256)
        icon=Composite(size,
                       (0,0),Solid("#ffe5ec",xysize=size),
                       (0,0),Transform(portrait,xysize=size))
        return AlphaMask(icon,Transform("gui/rw/milk.svg",xysize=size))
