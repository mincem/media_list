$(document).ready(function () {
  document.detailView = new DetailView();
  document.dataTableView = new DataTableView(
    $('#media-list-table'),
    dataTableColumns,
    filterEvents
  );

  $('.ml-row').click(renderDetailView);
});
