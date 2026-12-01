const SEVERITY_STYLES = {
  Grave: "bg-red-50 text-red-800 ring-red-200",
  Moderada: "bg-amber-50 text-amber-900 ring-amber-200",
  Menor: "bg-sky-50 text-sky-900 ring-sky-200",
  Desconhecida: "bg-stone-100 text-stone-700 ring-stone-200",
};

export function describeSource(alert) {
  if (alert.source === "DDInter") {
    return "Interação registrada em base científica.";
  }
  const percent = Math.round((alert.probability ?? 0) * 100);
  return `Possível interação, prevista pelo modelo com ${percent}% de confiança.`;
}

// "CLONAZEPAM ou RIVOTRIL com AGIIGRIP DUO": remédios com o mesmo fármaco
// aparecem juntos, porque a interação é a mesma
export function describeMedications(alert) {
  return `${alert.medications_a.join(" ou ")} com ${alert.medications_b.join(" ou ")}`;
}

export function alertKey(alert) {
  return `${alert.drug_a}-${alert.drug_b}`;
}

export function InteractionItem({ alert }) {
  return (
    <li className="space-y-1 rounded-md border border-stone-200 bg-white p-3">
      <div className="flex flex-wrap items-center gap-2">
        <span
          className={`rounded-full px-2 py-0.5 text-xs font-medium ring-1 ${SEVERITY_STYLES[alert.severity] ?? SEVERITY_STYLES.Desconhecida}`}
        >
          {alert.severity}
        </span>
        <span className="font-medium break-words">
          {alert.drug_a} + {alert.drug_b}
        </span>
      </div>
      <p className="text-sm text-stone-600 break-words">
        {describeMedications(alert)}
      </p>
      <p className="text-xs text-stone-500">{describeSource(alert)}</p>
    </li>
  );
}

export function InteractionAlerts({ alerts }) {
  if (alerts.length === 0) {
    return (
      <p className="rounded-md border border-dashed border-stone-300 p-6 text-center text-stone-600">
        Nenhuma interação entre os remédios de casa.
      </p>
    );
  }
  const serious = alerts.filter((alert) => alert.severity === "Grave").length;

  return (
    <section
      aria-labelledby="interactions-heading"
      className="space-y-3 rounded-lg border border-amber-200 bg-amber-50/60 p-4"
    >
      <div>
        <h2 id="interactions-heading" className="text-lg font-semibold">
          Interações entre os remédios de casa
        </h2>
        <p className="text-sm text-stone-700">
          {alerts.length === 1
            ? "1 combinação merece atenção"
            : `${alerts.length} combinações merecem atenção`}
          {serious > 0 && `, ${serious} grave${serious > 1 ? "s" : ""}`}.
        </p>
      </div>
      <ul className="space-y-2">
        {alerts.map((alert) => (
          <InteractionItem key={alertKey(alert)} alert={alert} />
        ))}
      </ul>
      <p className="text-xs text-stone-600">
        Consulte um farmacêutico ou médico antes de usar esses remédios juntos.
      </p>
    </section>
  );
}
