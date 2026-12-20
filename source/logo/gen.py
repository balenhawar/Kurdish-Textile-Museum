# Generates a woven-kilim style vector of the museum's green/red emblem (stair-stepped edges like real weaving)
S=3.0  # step size
def stair(pts):
    return 'M'+' L'.join(f'{x:.2f} {y:.2f}' for x,y in pts)+' Z'
    out=[pts[0]]
    for (x1,y1),(x2,y2) in zip(pts,pts[1:]+pts[:1]):
        dx,dy=x2-x1,y2-y1
        if abs(dx)<1e-6 or abs(dy)<1e-6:
            out.append((x2,y2));continue
        n=max(1,round(max(abs(dx),abs(dy))/S))
        x,y=x1,y1
        for i in range(n):
            # weave rule: move horizontally first, then vertically
            x+=dx/n; out.append((x,y)); y+=dy/n; out.append((x,y))
    return 'M'+' L'.join(f'{x:.2f} {y:.2f}' for x,y in out[:-1])+' Z'
G='#34914a';G2='#257339';R='#d63a22';R2='#b42c18';Y='#f4b934';Y2='#e09f22';D='#1f0f1a'
wingL=[(54,40),(10,40),(34,59),(10,78),(54,78)]
wingR=[(146,40),(190,40),(166,59),(190,78),(146,78)]
top=[(54,16),(100,31),(146,16),(146,40),(54,40)]
bot=[(54,102),(100,87),(146,102),(146,78),(54,78)]
dia=[(100,44),(134,59),(100,74),(66,59)]
dia2=[(100,50),(118,59),(100,68),(82,59)]
dia3=[(100,52.1),(113.9,59),(100,65.9),(86.1,59)]
svg=f'''<symbol id="logo" viewBox="0 0 200 118">
 <defs>
  <pattern id="lgw" width="3" height="3" patternUnits="userSpaceOnUse"><rect width="3" height="3" fill="#000" opacity="0"/><path d="M0 .5h3M0 2h3" stroke="#000" stroke-width=".55" opacity=".07"/></pattern>
  <linearGradient id="lgg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3ba052"/><stop offset="1" stop-color="{G2}"/></linearGradient>
  <linearGradient id="lgr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e2452a"/><stop offset="1" stop-color="{R2}"/></linearGradient>
  <linearGradient id="lgy" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fcc845"/><stop offset="1" stop-color="{Y2}"/></linearGradient>
  <radialGradient id="lgl" cx=".35" cy=".25" r=".9"><stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".14"/></radialGradient>
  <filter id="lgf" x="-4%" y="-6%" width="108%" height="112%" color-interpolation-filters="sRGB">
   <feTurbulence type="fractalNoise" baseFrequency="0.003 0.3" numOctaves="1" seed="2" result="rj"/>
   <feDisplacementMap in="SourceGraphic" in2="rj" scale="1.3" xChannelSelector="R" yChannelSelector="A" result="d0"/>
   <feTurbulence type="fractalNoise" baseFrequency="0.04" numOctaves="2" seed="4" result="w"/>
   <feDisplacementMap in="d0" in2="w" scale="1.2" xChannelSelector="R" yChannelSelector="G" result="d"/>
   <feTurbulence type="fractalNoise" baseFrequency="0.35 1.6" numOctaves="2" seed="9" result="n"/>
   <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -0.3 0.14" result="dk"/>
   <feComposite in="dk" in2="d" operator="in" result="dk2"/>
   <feTurbulence type="fractalNoise" baseFrequency="0.012 0.09" numOctaves="2" seed="21" result="ab"/>
   <feColorMatrix in="ab" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -0.6 0.34" result="ab2"/>
   <feComposite in="ab2" in2="d" operator="in" result="ab3"/>
   <feMerge><feMergeNode in="d"/><feMergeNode in="ab3"/><feMergeNode in="dk2"/></feMerge>
  </filter>
  <pattern id="lgrow" width="3.6" height="4.4" patternUnits="userSpaceOnUse">
   <rect width="3.6" height="4.4" fill="#000" fill-opacity=".14"/>
   <ellipse cx=".9" cy="1.1" rx=".98" ry="1.18" fill="url(#lgpip)"/><ellipse cx="2.7" cy="1.1" rx=".98" ry="1.18" fill="url(#lgpip)"/>
   <ellipse cx="0" cy="3.3" rx=".98" ry="1.18" fill="url(#lgpip)"/><ellipse cx="1.8" cy="3.3" rx=".98" ry="1.18" fill="url(#lgpip)"/><ellipse cx="3.6" cy="3.3" rx=".98" ry="1.18" fill="url(#lgpip)"/>
  </pattern>
  <radialGradient id="lgpip" cx=".42" cy=".38" r=".62"><stop offset="0" stop-color="#fff" stop-opacity=".16"/><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".18"/></radialGradient>
 </defs>
 <g filter="url(#lgf)">
 <rect x="1.4" y="1.4" width="197.2" height="115.2" rx="9" fill="{D}"/>
 <rect x="2.6" y="2.6" width="194.8" height="112.8" rx="8" fill="url(#lgg)"/>
 <g stroke="{D}" stroke-width="1.2" stroke-linejoin="round">
  <path d="{stair(wingL)}" fill="url(#lgr)"/>
  <path d="{stair(wingR)}" fill="url(#lgr)"/>
  <path d="{stair(top)}" fill="url(#lgr)"/>
  <path d="{stair(bot)}" fill="url(#lgr)"/>
  <rect x="54" y="40" width="92" height="38" rx="2" fill="url(#lgy)"/>
  <path d="{stair(dia)}" fill="url(#lgr)"/>
  <path d="{stair(dia2)}" fill="{D}"/>
  <path d="{stair(dia3)}" fill="{Y}" stroke="none"/>
 </g>
 <path d="M54 12v94M146 12v94" stroke="{D}" stroke-width="2.4" stroke-linecap="round"/>
 <rect x="2.6" y="2.6" width="194.8" height="112.8" rx="8" fill="url(#lgl)"/>
 <rect x="2.6" y="2.6" width="194.8" height="112.8" rx="8" fill="url(#lgrow)"/>
 <rect x="4" y="4" width="192" height="110" rx="6" fill="none" stroke="#000" stroke-opacity=".25" stroke-width=".8"/>
 </g>
</symbol>'''
open('/tmp/claude-0/s/882242365855/scratchpad/logo/logo-symbol.svg','w').write(svg)
open('/tmp/claude-0/s/882242365855/scratchpad/logo/logo.svg','w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 118" width="1000" height="590">'+svg.replace('<symbol id="logo" viewBox="0 0 200 118">','<g>').replace('</symbol>','</g>')+'</svg>')
print(len(svg))
