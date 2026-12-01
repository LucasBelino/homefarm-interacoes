export function TabNav({ tabs, value, onChange }) {
  return (
    <div
      role="tablist"
      aria-label="Seções do HomeFarm"
      className="flex gap-1 overflow-x-auto"
    >
      {tabs.map((tab) => {
        const selected = value === tab.value;
        return (
          <button
            key={tab.value}
            id={`tab-${tab.value}`}
            type="button"
            role="tab"
            aria-selected={selected}
            aria-controls={`painel-${tab.value}`}
            onClick={() => onChange(tab.value)}
            className={`flex shrink-0 items-center gap-2 border-b-2 px-3 py-2 text-sm font-medium ${
              selected
                ? "border-teal-700 text-teal-800"
                : "border-transparent text-stone-600 hover:text-stone-900"
            }`}
          >
            {tab.label}
            {tab.badge > 0 && (
              <span
                className={`rounded-full px-2 py-0.5 text-xs font-semibold ${tab.badgeClass}`}
              >
                {tab.badge}
              </span>
            )}
          </button>
        );
      })}
    </div>
  );
}
