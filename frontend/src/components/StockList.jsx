import { companyName, describeExpiry, formatDate } from "../format";

const STATUS_STYLES = {
  vencido: "bg-red-50 text-red-800 ring-red-200",
  vencendo: "bg-amber-50 text-amber-900 ring-amber-200",
  ok: "bg-emerald-50 text-emerald-800 ring-emerald-200",
};

export function StockList({ items, onEdit, onRemove }) {
  if (items.length === 0) {
    return (
      <p className="rounded-md border border-dashed border-stone-300 p-6 text-center text-stone-600">
        Nenhum remédio neste filtro.
      </p>
    );
  }

  return (
    <ul className="space-y-3">
      {items.map((item) => {
        const label = `${item.medication.name} lote ${item.batch}`;
        return (
          <li
            key={item.id}
            className="rounded-lg border border-stone-200 bg-white p-4"
          >
            <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
              <div className="min-w-0 space-y-1">
                <p className="text-xs font-medium tracking-wide text-teal-800 uppercase break-words">
                  {companyName(item.medication.company)}
                </p>
                <p className="font-medium break-words">
                  {item.medication.name}
                </p>
                {item.medication.active_ingredient && (
                  <p className="text-sm text-stone-600 break-words">
                    {item.medication.active_ingredient}
                  </p>
                )}
                <p className="text-sm text-stone-700">
                  Lote {item.batch} · {item.quantity}{" "}
                  {item.quantity === 1 ? "unidade" : "unidades"} ·{" "}
                  {item.location}
                </p>
                {item.frequency && (
                  <p className="text-sm text-stone-700 break-words">
                    Uso: {item.frequency}
                  </p>
                )}
                {item.notes && (
                  <p className="text-sm text-stone-500 break-words">
                    {item.notes}
                  </p>
                )}
              </div>
              <div className="flex shrink-0 flex-col items-start gap-1 sm:items-end">
                <span
                  className={`rounded-full px-2 py-0.5 text-xs font-medium ring-1 ${STATUS_STYLES[item.status]}`}
                >
                  {describeExpiry(item.days_to_expiry)}
                </span>
                <span className="text-xs text-stone-500">
                  Validade {formatDate(item.expiry_date)}
                </span>
              </div>
            </div>
            <div className="mt-3 flex gap-2">
              <button
                type="button"
                onClick={() => onEdit(item)}
                aria-label={`Editar ${label}`}
                className="rounded-md border border-stone-300 px-3 py-1 text-sm hover:bg-stone-100"
              >
                Editar
              </button>
              <button
                type="button"
                onClick={() => onRemove(item)}
                aria-label={`Remover ${label}`}
                className="rounded-md border border-red-200 px-3 py-1 text-sm text-red-700 hover:bg-red-50"
              >
                Remover
              </button>
            </div>
          </li>
        );
      })}
    </ul>
  );
}
