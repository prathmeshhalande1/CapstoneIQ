document.querySelectorAll('.add-project-status-option').forEach(item => {
    item.addEventListener('click', function (e) {
        e.preventDefault();
        const selectedValue = this.getAttribute('data-value');
        const input = document.getElementById('addProjectStatusInput');
        const btn = document.getElementById('addProjectStatusBtn');
        if (input) input.value = selectedValue;
        if (btn) btn.innerText = selectedValue;
    });
});

document.querySelectorAll('.add-project-build-health-option').forEach(item => {
    item.addEventListener('click', function (e) {
        e.preventDefault();
        const selectedValue = this.getAttribute('data-value');
        const input = document.getElementById('addProjectBuildHealthInput');
        const btn = document.getElementById('addProjectBuildHealthBtn');
        if (input) input.value = selectedValue;
        if (btn) btn.innerText = selectedValue;
    });
});