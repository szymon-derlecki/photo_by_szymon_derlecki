/* Simple lightbox for .photo-grid links.
   Click a photo to open it full screen; arrows / swipe-free buttons to move,
   Esc or click outside to close. No dependencies. */
(function () {
    var links = Array.prototype.slice.call(document.querySelectorAll('.photo-grid a.photo'));
    if (!links.length) return;

    var box = document.createElement('div');
    box.className = 'lightbox';
    box.innerHTML =
        '<button class="lb-close" aria-label="Close">&times;</button>' +
        '<button class="lb-prev" aria-label="Previous">&lsaquo;</button>' +
        '<img alt="" />' +
        '<button class="lb-next" aria-label="Next">&rsaquo;</button>';
    document.body.appendChild(box);

    var img = box.querySelector('img');
    var current = 0;

    function show(i) {
        current = (i + links.length) % links.length;
        img.src = links[current].getAttribute('href');
        img.alt = links[current].querySelector('img').alt;
    }

    function open(i) {
        show(i);
        box.classList.add('is-open');
        document.body.style.overflow = 'hidden';
    }

    function close() {
        box.classList.remove('is-open');
        document.body.style.overflow = '';
    }

    links.forEach(function (a, i) {
        a.addEventListener('click', function (e) {
            e.preventDefault();
            open(i);
        });
    });

    box.querySelector('.lb-close').addEventListener('click', close);
    box.querySelector('.lb-prev').addEventListener('click', function (e) { e.stopPropagation(); show(current - 1); });
    box.querySelector('.lb-next').addEventListener('click', function (e) { e.stopPropagation(); show(current + 1); });
    box.addEventListener('click', function (e) { if (e.target === box) close(); });

    document.addEventListener('keydown', function (e) {
        if (!box.classList.contains('is-open')) return;
        if (e.key === 'Escape') close();
        else if (e.key === 'ArrowLeft') show(current - 1);
        else if (e.key === 'ArrowRight') show(current + 1);
    });
})();

/* Light copy protection: no right-click "Save image", no drag-to-desktop.
   (Determined users can still screenshot; watermark covers that.) */
(function () {
    function isPhoto(el) {
        return el && el.closest && el.closest('.photo-grid, .lightbox');
    }
    document.addEventListener('contextmenu', function (e) {
        if (isPhoto(e.target)) e.preventDefault();
    });
    document.addEventListener('dragstart', function (e) {
        if (isPhoto(e.target)) e.preventDefault();
    });
})();
