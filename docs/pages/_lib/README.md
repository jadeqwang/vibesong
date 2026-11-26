# abswitch.js

Shared helper for local A/B video review pages (works over file://). Videos stay laid out and loading
(visibility:hidden, never display:none), src gets a `?v=` cache-buster, a switch waits for metadata + `seeked`
before swapping, overlapping switches are latest-wins, and a corner label names the version really showing.

```html
<div class="stage" id="stage"><video id="a" src="a.mp4" controls></video><video id="b" src="b.mp4" controls></video></div>
<script src="../_lib/abswitch.js"></script>
<script>
const ab=ABSwitch.create({stage:document.getElementById('stage'),version:'2026-11-25a'}); // bump version when files change
ab.add(a,'version A'); ab.add(b,'version B'); ab.start(a);                // first visible video
ab.onchange=el=>{/* update aria-pressed on your buttons */};
btnB.onclick=()=>ab.show(b);                  // keeps playhead, play state, rate; ab.show(b,{keep:false,play:true}) restarts
jumpBtn.onclick=()=>ab.jump(81.4-T0);         // seek current video (waits for seeked), then play
ab.bindKeys(()=>ab.show(ab.cur===a?b:a));      // V = your function, space = play/pause; ignores key repeat
</script>
```
`ab.show(el,{time,play,keep})`, `ab.cur`, `ab.busy`, `ab.label` (the corner element).
