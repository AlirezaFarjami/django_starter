// A draggable link swallows the mouse drag that would select its text: ids and
// emails sit inside links, and staff copy them.
document.querySelectorAll("a[href]").forEach(function (link) {
  link.draggable = false;
});

// On phones .table-stack turns each row into a card (panel.css); a card cell
// needs its column title, which the hidden header row would otherwise hold.
document.querySelectorAll("table.table-stack").forEach(function (table) {
  var titles = Array.from(table.querySelectorAll("thead th")).map(function (th) {
    return th.textContent.trim();
  });
  table.querySelectorAll("tbody tr").forEach(function (row) {
    var column = 0;
    Array.from(row.cells).forEach(function (cell) {
      if (cell.colSpan === 1 && titles[column] && !cell.hasAttribute("data-label")) {
        cell.setAttribute("data-label", titles[column]);
      }
      column += cell.colSpan;
    });
  });
});
