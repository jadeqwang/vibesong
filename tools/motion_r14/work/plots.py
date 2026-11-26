import sys, numpy as np, json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, '/home/jade/Documents/vibesong/engine/out/dev/motion_r14/work'); import eng_ana as E
O = '/home/jade/Documents/vibesong/engine/out/dev/motion_r14/'; W = O + 'work/'
B, OR, AQ, GR, TX, TX2 = '#257de0', '#f47230', '#00b894', '#999999', '#191919', '#666666'
plt.rcParams.update({'font.size': 10, 'axes.edgecolor': '#cccccc', 'axes.labelcolor': TX, 'xtick.color': TX2, 'ytick.color': TX2, 'axes.spines.top': False, 'axes.spines.right': False, 'grid.color': '#eeeeee'})
extra = sys.argv[1:]  # optional extra engine dumps (e.g. fix)
def apex_align(t, y, a, b):
    k = a + np.argmax(y[a:b + 1]); return t - t[k], y - y[k]
fig, axs = plt.subplots(1, 2, figsize=(12, 4.6), sharey=True)
S = 1.6 / 1.746   # stub metres -> 1.6 m Jade-equivalent
D = np.load(W + 'src_D_com.npy'); P = np.load(W + 'src_D_pel.npy')
for ax, (lab, src, key) in zip(axs, [('COM', D[:, 1], 'C'), ('pelvis', P[:, 1], 'pel')]):
    ts, ys = apex_align(D[:, 0], src * S * 100, 29, 40); m = (ts > -0.45) & (ts < 0.45)
    ax.plot(ts[m], ys[m], 'o-', color=B, lw=2, ms=4, label='source ref D (GVHMR, 24 fps)')
    runs = [('mix_jade', OR, 'engine --walk mix (current)')] + [(e, AQ, 'engine --walk mix --phys r14 (fix)') for e in extra]
    for name, col, l in runs:
        d = np.load(W + name + '_ana.npz'); t = d['t']; y = (d[key][:, 1] if key == 'pel' else d['C'][:, 1]) / E.UPM * 100
        a, b = np.searchsorted(t, 83.6), np.searchsorted(t, 84.6); te, ye = apex_align(t, y, a, b); m = (te > -0.45) & (te < 0.45)
        ax.plot(te[m], ye[m], '-', color=col, lw=2, label=l)
    tt = np.linspace(-0.45, 0.45, 100); ax.plot(tt, -0.5 * 9.81 * tt ** 2 * 100, '--', color=GR, lw=1.5, label='free fall at 9.81 m/s²')
    ax.set_ylim(-45, 5); ax.grid(True); ax.set_xlabel('time from apex (s)'); ax.set_title(f'{lab} height relative to apex (cm, Jade = 1.6 m)', color=TX, loc='left')
fj = json.load(open(O + 'eng_metrics_g.json')) if False else None
axs[0].set_ylabel('cm below apex'); axs[0].legend(frameon=False, loc='lower center', fontsize=9)
fig.tight_layout(); fig.savefig(O + 'jump_g_parabola.png', dpi=110)
# plot 2: Max under --walk mix: pelvis height (pops) and planted-foot sole height
fig, axs = plt.subplots(2, 1, figsize=(12, 5.6), sharex=True)
t, Dd, sole, top, rate = E.load('mix_max'); m = (t > 82.4) & (t < 86.37)
axs[0].plot(t[m], Dd['legs'][m, 1] / E.UPM * 100, color=B, lw=2, label='Max pelvis height')
dy = np.diff(Dd['legs'][:, 1]); pk = np.where((abs(dy) > 1.5) & m[1:])[0]
for k in pk: axs[0].annotate(f'+{dy[k] / E.UPM * 100:.0f} cm in 8 ms', (t[k + 1], Dd['legs'][k + 1, 1] / E.UPM * 100), xytext=(4, 6), textcoords='offset points', fontsize=8, color=TX)
axs[0].set_ylabel('cm'); axs[0].grid(True); axs[0].set_title('Max, --walk mix: pelvis height (IK drop released in one frame when a stretched stance lock ends)', loc='left', color=TX)
for sd, col in (('R', B), ('L', OR)):
    axs[1].plot(t[m], sole[sd][m] / E.UPM * 100, color=col, lw=1.5, label=f'{sd} sole height')
axs[1].set_ylabel('cm above ground'); axs[1].set_xlabel('song time (s)'); axs[1].grid(True); axs[1].legend(frameon=False, ncol=2)
axs[1].set_title('foot sole heights (a planted foot should sit at 0; the lifting foot hangs 2-7 cm over its lock before each pop)', loc='left', color=TX)
fig.tight_layout(); fig.savefig(O + 'max_pelvis_pops.png', dpi=110)
# plot 3: contact foot slip (ankle horizontal speed while planted), all dumps
fig, ax = plt.subplots(figsize=(8, 3.8)); names = ['cur_jade', 'ka_jade', 'mb_jade', 'mix_jade', 'mix_max', 'hy_jade']; vals = []
for n in names:
    t, Dd, sole, top, rate = E.load(n); m0 = (t > 82.4) & (t < 86.37); gnd = min(np.percentile(sole['R'][m0], 3), np.percentile(sole['L'][m0], 3)); v_all = []
    for sd in 'RL':
        c = (sole[sd] < gnd + 2.0) & m0; mm = c.copy()
        for a, b in E.runs(c, 1): mm[a:min(a + 4, b + 1)] = False; mm[max(a, b - 3):b + 1] = False
        A = Dd['toe' + sd]; v = np.r_[0, np.hypot(np.diff(A[:, 0]), np.diff(A[:, 2])) * rate] / E.UPM; v_all += list(v[mm])
    vals.append(v_all)
ax.boxplot(vals, showfliers=False, patch_artist=True, boxprops=dict(facecolor='#dbe9fa', color=B), medianprops=dict(color=TX), whiskerprops=dict(color=B), capprops=dict(color=B))
ax.set_xticks(range(1, len(names) + 1), names); ax.set_ylabel('m/s'); ax.grid(True, axis='y'); ax.set_title('planted toe horizontal speed (should be 0); box = IQR, whiskers 1.5 IQR', loc='left', color=TX)
fig.tight_layout(); fig.savefig(O + 'foot_slip_contact.png', dpi=110); print('plots ok')
