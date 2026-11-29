document.detailView = new DetailView();
document.dataTableView = new DataTableView(
  document.getElementById('media-list-table'),
  dataTableColumns,
  filterEvents
);

// One listener on the table body: Scroller keeps only the rows near the screen in the page, so listeners
// put on the rows themselves would miss the ones added while scrolling.
document.querySelector('#media-list-table tbody').addEventListener('click', (event) => {
  const row = event.target.closest('.ml-row');
  if (row) renderDetailView.call(row);
});
