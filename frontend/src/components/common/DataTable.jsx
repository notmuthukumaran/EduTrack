import EmptyState from './EmptyState'

export default function DataTable({
  columns,
  data = [],
  rowKey = 'id',
  emptyMessage = 'No records found.',
}) {

  return (
    <div className="w-full min-w-0 overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">

      <div
        role="region"
        aria-label="Records table"
        tabIndex={0}
        className="max-w-full overflow-x-auto focus-visible:outline-2 focus-visible:outline-primary"
      >

        <table className="w-full text-left text-sm">

          <thead className="border-b border-slate-200 bg-slate-50">
            <tr>
              {columns.map((column) => (
                <th
                  key={column.key}
                  scope="col"
                  className={`whitespace-nowrap px-3 py-3 font-semibold text-slate-600 sm:px-5 sm:py-4 ${column.className || ''}`}
                >
                  {column.label}
                </th>
              ))}
            </tr>
          </thead>

          <tbody className="divide-y divide-slate-100">

            {data.length === 0 ? (
              <tr>
                <td colSpan={columns.length}>
                  <EmptyState description={emptyMessage} />
                </td>
              </tr>
            ) : (
              data.map((row) => (
                <tr
                  key={row[rowKey]}
                  className="transition hover:bg-slate-50"
                >
                  {columns.map((column) => (
                    <td
                      key={column.key}
                      className={`px-3 py-3 text-slate-700 sm:px-5 sm:py-4 ${column.className || ''}`}
                    >
                      {column.render
                        ? column.render(row)
                        : row[column.key] ?? '—'}
                    </td>
                  ))}
                </tr>
              ))
            )}

          </tbody>
        </table>
      </div>
    </div>
  )
}
