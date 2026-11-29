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
      // Scroller draws only the rows near the screen, while the scrollbar still covers the whole list.
      // It places rows by the height of one of them, so all rows must be the same height (see style.css).
      scroller: true,
      scrollY: '72vh',
      scrollCollapse: true,
      // No page length selector, search box or paging buttons: the list is one continuous scroll.
      layout: {topStart: null, topEnd: null, bottomEnd: null},
    };
  }
}
