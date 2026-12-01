export function formatDate(isoDate) {
  const [year, month, day] = isoDate.split("-");
  return `${day}/${month}/${year}`;
}

export function formatRegistration(registration) {
  const match = /^(\d)(\d{4})(\d{4})$/.exec(registration);
  return match ? match.slice(1).join(".") : registration;
}

export function companyName(company) {
  if (!company) return "Farmacêutica não informada";
  return company.replace(/^\d+\s*-\s*/, "");
}

export function describeExpiry(days) {
  if (days < -1) return `Vencido há ${-days} dias`;
  if (days === -1) return "Venceu ontem";
  if (days === 0) return "Vence hoje";
  if (days === 1) return "Vence amanhã";
  return `Vence em ${days} dias`;
}
