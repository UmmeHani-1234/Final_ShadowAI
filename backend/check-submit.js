const fetch = globalThis.fetch || require("node-fetch");
(async () => {
  try {
    const loginRes = await fetch("https://final-codeamble.onrender.com/api/hospital/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email: "admin@stxaviergeneral.org", password: "Hospital@123" })
    });
    const loginData = await loginRes.json();
    console.log('LOGIN', loginRes.status, JSON.stringify(loginData));
    if (!loginRes.ok) return;
    const token = loginData.token;
    const submitRes = await fetch("https://final-codeamble.onrender.com/api/hospital/submissions", {
      method: "POST",
      headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
      body: JSON.stringify({ reportDate: "2026-08-09", disease: "Dengue", suspectedCases: 5, confirmedCases: 2, admissions: 1, testsConducted: 12, positiveTests: 2, icuAdmissions: 0, bedOccupancy: 24, notes: "test upload" })
    });
    const submitData = await submitRes.json();
    console.log('SUBMIT', submitRes.status, JSON.stringify(submitData));
    const historyRes = await fetch("https://final-codeamble.onrender.com/api/hospital/submissions", {
      method: "GET",
      headers: { Authorization: `Bearer ${token}` }
    });
    const historyData = await historyRes.json();
    console.log('HISTORY', historyRes.status, Array.isArray(historyData) ? historyData.slice(0,3) : historyData);
  } catch (err) {
    console.error('ERROR', err);
  }
})();
