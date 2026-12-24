export const routes = [
      { code: "K1", type: "koridor", color: "#00A64F", name: "Leuwipanjang – Soreang", operator: "Perum DAMRI", hours: "04:40–20:30", note: "Jumlah halte 17 vs 18 antar sumber." },
      { code: "K2", type: "koridor", color: "#ED1C24", name: "Kota Baru Parahyangan – Alun-Alun Bandung", operator: "PT Big Bird", hours: "04:30–20:00", note: "" },
      { code: "K3", type: "koridor", color: "#562B63", name: "Baleendah – BEC", operator: "PT Big Bird", hours: "04:30–20:00", note: "" },
      { code: "K4", type: "koridor", color: "#2E3192", name: "Leuwipanjang – Unpad Dipatiukur", operator: "Perum DAMRI", hours: "04:30–20:30", note: "" },
      { code: "K5", type: "koridor", color: "#EC008C", name: "Unpad Dipatiukur – Unpad Jatinangor", operator: "Perum DAMRI · Tol", hours: "04:30–19:30*", note: "Jam akhir tercatat 19:30 (resmi) vs 20:10 (pembanding)." },
      { code: "K6", type: "koridor", color: "#F04B23", name: "Leuwipanjang – Majalaya", operator: "Perum DAMRI", hours: "06:00–14:00*", note: "Beroperasi sampai siang; 14:00 (resmi) vs 13:00 (pembanding)." },
      { code: "FD1", type: "feeder", color: "#22B473", name: "Soetta Kiaracondong – Pasar Baru ABC", operator: "Feeder · Kobanter Baru", hours: "05:00–20:00", note: "Perlu verifikasi resmi Dishub Jabar." },
      { code: "FD2", type: "feeder", color: "#C0282C", name: "Cicadas Kiaracondong – Telkom Rajawali", operator: "Feeder · Kobanter Baru", hours: "05:00–20:00", note: "Perlu verifikasi resmi Dishub Jabar." }
    ]

export type Route = typeof routes[number]
