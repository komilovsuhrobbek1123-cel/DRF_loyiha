const API_URL = "/api/doctors/";

function cardParts(doctor) {
  const price = doctor.price.toLocaleString("uz-UZ");
  return [
    doctor.full_name,
    `${doctor.specialty_name}, tajriba: ${doctor.experience} yil`,
    `${doctor.room}-xona, ${price} so'm`,
  ];
}

