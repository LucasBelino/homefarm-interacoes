export const BATCH_MAX_LENGTH = 50;
export const LOCATION_MAX_LENGTH = 60;
export const FREQUENCY_MAX_LENGTH = 120;
export const NOTES_MAX_LENGTH = 300;

export function validateStockItem(values) {
  const errors = {};
  const batch = values.batch.trim();
  const location = values.location.trim();
  const frequency = values.frequency.trim();
  const notes = values.notes.trim();
  const quantity = Number(values.quantity);

  if (!values.registrationNumber) {
    errors.medication = "Selecione um medicamento.";
  }
  if (!batch) {
    errors.batch = "Informe o lote.";
  } else if (batch.length > BATCH_MAX_LENGTH) {
    errors.batch = `O lote deve ter no máximo ${BATCH_MAX_LENGTH} caracteres.`;
  }
  if (!values.expiryDate) {
    errors.expiryDate = "Informe a validade.";
  }
  if (!Number.isInteger(quantity) || quantity < 1 || quantity > 999) {
    errors.quantity = "A quantidade deve ser um número inteiro de 1 a 999.";
  }
  if (!location) {
    errors.location = "Informe onde o remédio está guardado.";
  } else if (location.length > LOCATION_MAX_LENGTH) {
    errors.location = `O local deve ter no máximo ${LOCATION_MAX_LENGTH} caracteres.`;
  }
  if (frequency.length > FREQUENCY_MAX_LENGTH) {
    errors.frequency = `A frequência deve ter no máximo ${FREQUENCY_MAX_LENGTH} caracteres.`;
  }
  if (notes.length > NOTES_MAX_LENGTH) {
    errors.notes = `A observação deve ter no máximo ${NOTES_MAX_LENGTH} caracteres.`;
  }

  return {
    errors,
    payload: {
      registration_number: values.registrationNumber,
      batch,
      expiry_date: values.expiryDate,
      quantity,
      location,
      frequency: frequency || null,
      notes: notes || null,
    },
  };
}
