// The fifth sheet: Ririqian chapters one and two. A used-tank lot, an oil field, a ministry, a missile base.
export default ({ star, svg, T, A, R, rq }) => {
  const bg = c => `<div style="inset:0;background:${c}"></div>`, L = (t, x, y, s, o = '') => `<div style="left:${x}px;top:${y}px;font-size:${s}px;line-height:1.1;white-space:nowrap;${o}">${t}</div>`, box = (c, w = 4, i = 8) => `<div style="inset:${i}px;border:${w}px solid ${c}"></div>`, dark = 'color:#1c1a18', GO = '#e6b84a', RED = '#8a1410';
  const paper = (c = '#ece4cd') => `${bg(c)}<div style="inset:0;background:radial-gradient(circle at 80% 90%,#0000 55%,#7a5a2a26)"></div>`, rule = (y, c = '#222', h = 3, i = 14) => `<div style="left:${i}px;right:${i}px;top:${y}px;height:${h}px;background:${c}"></div>`;
  const tag = (a, b, c) => [300, 196, () => `${bg('#f3e6bd')}${box('#b3261c', 5, 7)}${T(a, 22, 42, 'color:#b3261c')}${T(b, 72, 25, dark + ';font-weight:600')}${T(c, 112, 62, dark)}`];
  const drop = (x, y, s, c) => `<path transform="translate(${x} ${y}) scale(${s})" d="M0 -20 C10 -4 16 4 16 14 A16 15 0 0 1 -16 14 C-16 4 -10 -4 0 -20Z" fill="${c}"/>`;
  return {
    // the lot
    qash_sign: [900, 190, () => `${bg('linear-gradient(#c22a22,#8a1410)')}${box('#f2cf6a', 6, 10)}${T('QASH &amp; SONS', 22, 82, `color:${GO};letter-spacing:5px`)}${T('NEARLY NEW TANKS', 112, 50, 'color:#fff;letter-spacing:7px')}`],
    qash_board: [420, 250, () => `${bg('#f4efe0')}${box('#1f5f8a', 6, 8)}${T('TODAY ONLY', 24, 46, 'color:#b3261c')}${T('Buy two tanks,', 82, 34, dark)}${T('get the third one back', 120, 34, dark)}${T('No questions. No engines.', 176, 27, 'color:#1f5f8a;font-weight:600')}`],
    tag_a: tag('ONE OWNER', 'Driven only to parades', '1,100 QIR'), tag_b: tag('LOW MILEAGE', 'Never found the front', '900 QIR'), tag_c: tag('NO REVERSE', 'Our Leader does not need it', '650 QIR'), tag_d: tag('SOLD', 'Engine sold separately', 'SOLD'), tag_e: tag('FAMILY TANK', 'Seats three, or five friends', '1,400 QIR'),
    // the field
    kf_gate: [900, 200, () => `${bg('#f0ead8')}<div style="left:0;top:0;bottom:0;width:150px;background:#1d6a4a"></div>${svg(900, 200, drop(75, 104, 3, '#f0ead8'))}${L('حقل خريّق النفطي', 520, 12, 54, `font-family:'Reem Kufi';direction:rtl;${dark}`)}${L('KHURRAYQ OIL FIELD', 182, 82, 66, dark)}${L('No smoking. No open flames.', 184, 150, 34, `color:${RED};font-weight:600`)}`],
    kf_days: [420, 260, () => `${bg('#1d6a4a')}${T('DAYS WITHOUT A FIRE', 20, 42, 'color:#f0ead8')}<div style="left:135px;top:80px;width:150px;height:130px;background:#f0ead8"></div>${T('0', 72, 130, dark)}${T('Safety is everyone’s job', 218, 24, 'color:#cfe0d4;font-weight:600')}`],
    kf_well: [260, 170, () => `${bg('#f0ead8')}${box('#1d6a4a', 6, 6)}${T('WELL', 16, 40, 'color:#1d6a4a')}${T('9', 46, 100, dark)}`], kf_station: [700, 130, () => `${bg('#1d6a4a')}${T('GATHERING STATION 2', 14, 64, 'color:#f0ead8')}${T('All visitors must sign in. Then sign out.', 84, 28, 'color:#cfe0d4;font-weight:600')}`],
    kf_farm: [420, 130, () => `${bg('#f0ead8')}${T('TANK FARM', 12, 58, dark)}${T('Not that kind of tank', 78, 32, 'color:#1d6a4a;font-weight:600')}`],
    ban_10k: [1200, 170, () => `${bg('linear-gradient(#a01512,#6d0a0a)')}${svg(1200, 170, star(80, 85, 44) + star(1120, 85, 44))}${T('10,000 TANKS', 8, 104, `color:${GO};letter-spacing:12px`)}${T('Please do not count them', 116, 40, 'color:#f6e6c4;font-weight:600;letter-spacing:3px')}`],
    kf_drum: [300, 200, () => `${bg('#3f4f3a')}${T('DIESEL', 24, 70, 'color:#f0ead8')}${T('Now with more water', 110, 30, 'color:#e6c45a;font-weight:600')}`],
  }; void star; void A; void R; void rq; void rule; void paper;
};
