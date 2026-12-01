export const STATUS_OPTIONS = [
  { value: "", label: "Todos" },
  { value: "vencido", label: "Vencidos" },
  { value: "vencendo", label: "Vencendo" },
  { value: "ok", label: "Em dia" },
];

export function StatusFilter({ value, onChange }) {
  return (
    <fieldset className="flex flex-wrap gap-2">
      <legend className="sr-only">Filtrar por validade</legend>
      {STATUS_OPTIONS.map((option) => (
        <button
          key={option.value || "todos"}
          type="button"
          aria-pressed={value === option.value}
          onClick={() => onChange(option.value)}
          className={`rounded-full border px-3 py-1 text-sm ${
            value === option.value
              ? "border-teal-700 bg-teal-700 text-white"
              : "border-stone-300 hover:bg-stone-100"
          }`}
        >
          {option.label}
        </button>
      ))}
    </fieldset>
  );
}
