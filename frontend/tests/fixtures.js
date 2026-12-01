export const SINVASTATINA = {
  registration_number: "100470472",
  name: "SINVASTATINA",
  active_ingredient: "sinvastatina",
  regulatory_category: "Genérico",
  therapeutic_class: "ANTILIPEMICOS",
  company: "61286647000116 - SANDOZ DO BRASIL INDÚSTRIA FARMACÊUTICA LTDA",
  registration_status: "Ativo",
  registration_expiry: "2029-12-01",
};

export const SINEX = {
  ...SINVASTATINA,
  registration_number: "121430006",
  name: "SINEX AP",
  active_ingredient: "cloridrato de oximetazolina",
  registration_status: "Inativo",
};

export function stockItem(overrides = {}) {
  return {
    id: 1,
    registration_number: "100470472",
    batch: "SV2207",
    expiry_date: "2027-08-01",
    quantity: 2,
    location: "Armário da cozinha",
    frequency: null,
    notes: null,
    status: "ok",
    days_to_expiry: 245,
    medication: {
      name: "SINVASTATINA",
      active_ingredient: "sinvastatina",
      company: "61286647000116 - SANDOZ DO BRASIL INDÚSTRIA FARMACÊUTICA LTDA",
      registration_status: "Ativo",
    },
    ...overrides,
  };
}

export const INTERACAO_GRAVE = {
  medication_a: "SINVASTATINA",
  medication_b: "CLARITROMICINA",
  drug_a: "sinvastatina",
  drug_b: "claritromicina",
  severity: "Grave",
  source: "DDInter",
  probability: null,
};

export const INTERACAO_PREVISTA = {
  medication_a: "NOVALGINA",
  medication_b: "LOSARTANA POTÁSSICA",
  drug_a: "dipirona",
  drug_b: "losartana",
  severity: "Moderada",
  source: "Modelo",
  probability: 0.72,
};
