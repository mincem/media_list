document.detailView = new DetailView();
document.querySelectorAll('.media-grid-item').forEach((item) => item.addEventListener('click', renderDetailView));
