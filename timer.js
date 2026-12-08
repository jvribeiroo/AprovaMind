const timer = document.querySelector("[data-timer]");
if (timer) {
    const deadline = Date.now() + Number(timer.dataset.timer) * 1000;
    const update = () => {
        const seconds = Math.max(0, Math.ceil((deadline - Date.now()) / 1000));
        timer.textContent = [Math.floor(seconds / 3600), Math.floor(seconds % 3600 / 60), seconds % 60]
            .map(value => String(value).padStart(2, "0")).join(":");
        if (seconds === 0) {
            clearInterval(interval);
            window.location.reload();
        }
    };
    const interval = window.setInterval(update, 1000);
    if (Number(timer.dataset.timer) > 0) update();
    else clearInterval(interval);
}
