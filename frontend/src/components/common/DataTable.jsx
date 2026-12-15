import EmptyState from './EmptyState'

export default function DataTable({
  columns,
  data = [],
  rowKey = 'id',
  emptyMessage = 'No records found.',
}) {

  return (
    <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">

      <div className="overflow-x-auto">

        <table className="w-full text-left text-sm">

          <thead className="border-b border-slate-200 bg-slate-50">

            <tr>
              {columns.map((column) => (
                <th
                  key={column.key}
                  scope="col"
                  className={`whitespace-nowrap px-5 py-4 font-semibold text-slate-600 ${column.className || ''}`}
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
                      className={`px-5 py-4 text-slate-700 ${column.className || ''}`}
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