document.detailView = new DetailView();
document.dataTableView = new DataTableView(
  document.getElementById('media-list-table'),
  dataTableColumns,
  filterEvents
);

document.querySelectorAll('.ml-row').forEach((row) => row.addEventListener('click', renderDetailView));
