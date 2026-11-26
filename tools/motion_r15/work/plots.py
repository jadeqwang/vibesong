# motion_r15 before/after plots -> out/dev/motion_r15/plots/
import sys, json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, '/home/jade/Documents/vibesong/engine/out/dev/motion_r15/work'); import metrics as M
E = M.E; CM = M.CM; O = '/home/jade/Documents/vibesong/engine/out/dev/motion_r15/plots/'; R14 = '/home/jade/Documents/vibesong/engine/out/dev/motion_r14/work/'
C3 = {'mix': '#f47230', 'r14': '#999999', 'r15': '#257de0', 'src': '#00b894'}
plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False, 'grid.color': '#eeeeee'})
# 1: Jade jump, COM + pelvis height vs song time, with the bar and a 9.81 parabola fitted at the r15 apex
fig, axs = plt.subplots(1, 2, figsize=(13, 4.6), sharey=True)
for ax, key in zip(axs, ('COM', 'pelvis')):
    for n, lab in (('mix_jade', 'mix'), ('r14_jade', 'r14'), ('r15_jade', 'r15')):
        t, D, sole, top, rate = E.load(n); y = (E.com(D)[:, 1] if key == 'COM' else D['legs'][:, 1]) * CM; m = (t > 83.4) & (t < 85.0)
        ax.plot(t[m], y[m], color=C3[lab], lw=2, label={'mix': '--walk mix (current)', 'r14': '--phys r14', 'r15': '--phys r15'}[lab])
        if lab == 'r15': k = np.argmax(np.where(m, y, -1e9)); tt = np.linspace(t[k] - 0.22, t[k] + 0.22, 60); ax.plot(tt, y[k] - 0.5 * 9.81 * (tt - t[k]) ** 2 * 100, '--', color='#333', lw=1.2, label='free fall 9.81 m/s² (at the r15 apex)')
    ax.axvline(84.352, color='#aaa', lw=1, ls=':'); ax.text(84.36, ax.get_ylim()[0] if False else 0, '', fontsize=8)
    ax.set_title(f'Jade {key} height (cm, Jade = 1.6 m); dotted = the 84.35 s bar', loc='left'); ax.set_xlabel('song time (s)'); ax.grid(True)
axs[0].set_ylabel('cm'); axs[0].legend(frameon=False, fontsize=8, loc='upper left'); fig.tight_layout(); fig.savefig(O + 'jade_jump.png', dpi=110)
# 2: pelvis height of the three heroes, mix vs r15
fig, axs = plt.subplots(3, 1, figsize=(13, 8), sharex=True)
for ax, h in zip(axs, ('jade', 'max', 'charlie')):
    for v in ('mix', 'r15'):
        t, D, sole, top, rate = E.load(f'{v}_{h}'); m = (t > 82.4) & (t < 86.4); ax.plot(t[m], D['legs'][m, 1] * CM, color=C3[v], lw=1.8, label={'mix': '--walk mix (current)', 'r15': '--phys r15'}[v])
    ax.set_title(f'{h.capitalize()}: pelvis height (cm); current = IK pelvis drop released in one frame (pops), r15 = smooth envelope + leg-swing stride', loc='left', fontsize=9); ax.grid(True); ax.set_ylabel('cm')
axs[0].legend(frameon=False, ncol=2); axs[-1].set_xlabel('song time (s)'); fig.tight_layout(); fig.savefig(O + 'pelvis_pops.png', dpi=110)
# 3: numbers
J = json.load(open('/home/jade/Documents/vibesong/engine/out/dev/motion_r15/metrics.json'))
fig, axs = plt.subplots(1, 3, figsize=(13, 3.8))
lab = ['Jade', 'Max', 'Charlie']; x = np.arange(3); w = 0.38
for ax, key, title in ((axs[0], 'pel_step30_max_cm', 'max pelvis step per 30 fps frame (cm)'),):
    ax.bar(x - w / 2, [J[f'mix_{h}'][key] for h in ('jade', 'max', 'charlie')], w, color=C3['mix'], label='current'); ax.bar(x + w / 2, [J[f'r15_{h}']['pel_step30_walk_max_cm'] for h in ('jade', 'max', 'charlie')], w, color=C3['r15'], label='r15 (outside the jump)')
    ax.set_xticks(x, lab); ax.set_title(title, loc='left'); ax.legend(frameon=False)
ax = axs[1]; g = [J['mix_jade']['air_tight'][0]['g_com'], J['r14_jade']['air_tight'][0]['g_com'], J['r15_jade']['air_tight'][0]['g_com']]
ax.bar([0, 1, 2], g, color=[C3['mix'], C3['r14'], C3['r15']]); ax.axhline(9.81, color='#333', ls='--', lw=1); ax.set_xticks([0, 1, 2], ['current', 'r14', 'r15']); ax.set_title('Jade jump: implied g of the COM (m/s²)', loc='left')
ax = axs[2]; d = [J[f'{v}_jade']['crouch_depth_cm'] for v in ('mix', 'r14', 'r15')]
ax.bar([0, 1, 2], d, color=[C3['mix'], C3['r14'], C3['r15']]); ax.axhline(28, color=C3['src'], ls='--', lw=1.2); ax.text(2.45, 28.5, 'source 28', color=C3['src'], fontsize=8, ha='right'); ax.set_xticks([0, 1, 2], ['current', 'r14', 'r15']); ax.set_title('crouch: pelvis apex - crouch bottom (cm)', loc='left')
fig.tight_layout(); fig.savefig(O + 'numbers.png', dpi=110); print('plots done')
