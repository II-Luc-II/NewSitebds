(() => {
    const panel = document.getElementById('adminContent');

    function labelTables() {
        document.querySelectorAll('.desk .table-container table').forEach(table => {
            if (!table.tHead) return;
            const labels = Array.from(table.tHead.rows[0].cells)
                .flatMap(cell => Array(cell.colSpan).fill(cell.textContent.trim()));
            for (const cell of table.querySelectorAll('tbody td:not([colspan])')) {
                cell.dataset.column = labels[cell.cellIndex] || '';
            }
            table.classList.add('desk-responsive');
        });
    }

    labelTables();
    document.addEventListener('htmx:afterSwap', labelTables);
    if (!panel) return;
    const error = document.querySelector('.desk-error');
    document.addEventListener('keydown', event => {
        if (event.key === 'Escape') document.querySelector('#modalHost .btn-close')?.click();
    });
    const links = document.querySelectorAll('.desk-nav [data-panel]');
    const setCurrent = key => {
        for (const link of links) {
            if (link.dataset.panel === key) link.setAttribute('aria-current', 'page');
            else link.removeAttribute('aria-current');
        }
    };
    document.addEventListener('htmx:afterSwap', event => {
        if (event.detail.target.id === 'modalHost') {
            const dialog = document.querySelector('#modalHost .desk-dialog');
            if (dialog && window.initAddressAutocomplete) window.initAddressAutocomplete(dialog);
        }
        if (event.detail.target !== panel) return;
        error.hidden = true;
        const url = new URL(event.detail.xhr.responseURL);
        setCurrent(url.searchParams.get('section') || 'dashboard');
        panel.focus({preventScroll: true});
    });
    document.addEventListener('htmx:historyRestore', () => {
        setCurrent(new URLSearchParams(location.search).get('section') || 'dashboard');
    });
    for (const event of ['htmx:responseError', 'htmx:sendError']) {
        document.addEventListener(event, () => {
            error.hidden = false;
        });
    }
    document.addEventListener('input', event => {
        if (!event.target.matches('[data-filter-table]')) return;
        const term = event.target.value.trim().toLocaleLowerCase('fr');
        const rows = panel.querySelectorAll('tbody tr:not(.filter-empty)');
        let matches = 0;
        for (const row of rows) {
            row.hidden = !row.textContent.toLocaleLowerCase('fr').includes(term);
            if (!row.hidden) matches++;
        }
        const empty = panel.querySelector('.filter-empty');
        if (empty) empty.hidden = matches > 0;
    });
    const invalid = panel.querySelector('.modal[data-invalid]');
    if (invalid) bootstrap.Modal.getOrCreateInstance(invalid).show();
})();
