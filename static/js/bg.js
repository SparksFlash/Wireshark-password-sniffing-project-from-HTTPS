/* security-themed background: radar sweep + grid + occasional blips */
(function () {
    const canvas = document.getElementById('bg-canvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    let w = canvas.width = innerWidth, h = canvas.height = innerHeight;
    window.addEventListener('resize', () => { w = canvas.width = innerWidth; h = canvas.height = innerHeight; });

    // radar params
    const cx = () => w * 0.15; // center-left
    const cy = () => h * 0.7;
    const maxR = () => Math.max(w, h);
    let angle = 0;
    const blips = [];

    function spawnBlip() {
        blips.push({
            x: cx() + (Math.random() - 0.5) * w * 0.6,
            y: cy() + (Math.random() - 0.5) * h * 0.4,
            life: 120 + Math.random() * 240,
            age: 0
        });
    }

    // initial blips
    for (let i = 0; i < 6; i++) spawnBlip();

    function drawGrid() {
        ctx.save();
        ctx.strokeStyle = 'rgba(255,255,255,0.03)';
        ctx.lineWidth = 1;
        const step = Math.max(60, Math.min(140, w / 12));
        for (let x = 0; x < w; x += step) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, h); ctx.stroke(); }
        for (let y = 0; y < h; y += step) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(w, y); ctx.stroke(); }
        ctx.restore();
    }

    function tick() {
        ctx.clearRect(0, 0, w, h);

        // faint vignette
        const g = ctx.createRadialGradient(w * 0.5, h * 0.5, 0, w * 0.5, h * 0.5, Math.max(w, h));
        g.addColorStop(0, 'rgba(3,16,41,0)'); g.addColorStop(1, 'rgba(2,8,20,0.35)');
        ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);

        // network grid
        drawGrid();

        // radar sweep
        const x = cx(), y = cy();
        const r = Math.min(w, h) * 0.9;

        // concentric circles
        ctx.save();
        ctx.translate(x, y);
        for (let i = 1; i <= 4; i++) {
            ctx.beginPath(); ctx.strokeStyle = `rgba(255,184,107,${0.03 * i})`; ctx.lineWidth = 1; ctx.arc(0, 0, (r / 4) * i, 0, Math.PI * 2); ctx.stroke();
        }

        // sweep gradient
        angle += 0.01;
        const sweep = ctx.createRadialGradient(0, 0, 0, 0, 0, r);
        sweep.addColorStop(0, 'rgba(255,184,107,0.18)');
        sweep.addColorStop(1, 'rgba(255,184,107,0.0)');
        ctx.rotate(angle);
        ctx.fillStyle = sweep;
        ctx.beginPath(); ctx.moveTo(0, 0); ctx.arc(0, 0, r, -0.3, 0.3); ctx.closePath(); ctx.fill();

        // center dot
        ctx.fillStyle = 'rgba(255,184,107,0.9)'; ctx.beginPath(); ctx.arc(0, 0, 4, 0, Math.PI * 2); ctx.fill();
        ctx.restore();

        // blips
        for (let i = blips.length - 1; i >= 0; i--) {
            const b = blips[i]; b.age++;
            const a = 1 - b.age / b.life;
            ctx.beginPath(); ctx.fillStyle = `rgba(255,160,80,${0.9 * a})`; ctx.arc(b.x, b.y, 3 + 2 * a, 0, Math.PI * 2); ctx.fill();
            if (b.age > b.life) blips.splice(i, 1);
        }

        if (Math.random() < 0.02) spawnBlip();

        requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
})();
