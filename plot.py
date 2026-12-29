def scatter(pairs):
 out=['<svg class="pairs-chart" role="img" aria-label="Among 45 pairs of annual maps, 2024 and 2026 have the closest totals and the second most cells changing class." viewBox="0 0 468 303" xmlns="http://www.w3.org/2000/svg" font-family="Arial,sans-serif" font-size="16" fill="#485960">']
 def text(x,y,t,a='start',s=''):out.append(f'<text x="{x}" y="{y}" text-anchor="{a}" {s}>{t}</text>')
 def x(n):return 61+n/80000*379
 def y(n):return 246-n/160000*200
 text(0,19,'Cells changing class',s='fill="#11222e" font-weight="600"')
 for i in range(5):
  yy=y(i*40000);xx=x(i*20000)
  out.append(f'<path d="M61 {yy}H440" stroke="#c8d5db"/>')
  text(50,yy+5,str(i*40)+'k'if i else '0','end')
  text(xx,267,str(i*20)+'k'if i else '0','middle')
 for i,r in reversed(list(enumerate(pairs))):
  c='#ba3d14' if i==0 else '#104269'
  xx=x(int(r['absolute_difference']));yy=y(int(r['different']))
  out.append(f'<circle cx="{xx:.3f}" cy="{yy:.3f}" r="{6 if i==0 else 4.6}" fill="{c}" opacity="{1 if i==0 else 0.75}" stroke="white" stroke-width="1"><title>{r["start"]} to {r["end"]}. {int(r["different"]):,} switched, net {int(r["difference"]):+,}.</title></circle>')
 out.append('<path d="M69 54L91 35H106" fill="none" stroke="#ba3d14"/>')
 text(112,40,'2024 and 2026',s='fill="#ab3918" font-weight="bold"')
 text(251,297,'Absolute difference in non-sea totals','middle','fill="#11222e" font-weight="600"')
 return ''.join(out)+'</svg>'
