class DataTableView {
  constructor(element, columns, eventBindings) {
    this.dataTableColumns = columns;
    this.table = new DataTable(element, this.dataTableOptions());
    this.bindEvents(eventBindings);
  }

  bindEvents(eventBindings) {
    for (let i = 0; i < eventBindings.length; i++) {
      eventBindings[i](this.table);
    }
  }

  dataTableOptions() {
    return {
      columns: this.dataTableColumns,
      order: [[2, 'asc']],
      paging: false,
      scrollY: '72vh',
      scrollCollapse: true,
      layout: {topStart: null, topEnd: null}, // No page length selector (paging is off) or search box
    };
  }
}
