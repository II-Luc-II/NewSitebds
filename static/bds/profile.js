(() => {
  const input = document.querySelector('.profile-fields input[name="address"]');
  const suggestions = document.getElementById('profile-addresses');
  if (!input || !suggestions) return;

  let timer;
  input.addEventListener('input', () => {
    clearTimeout(timer);
    suggestions.replaceChildren();
    const query = input.value.trim();
    if (query.length < 3) return;
    timer = setTimeout(async () => {
      try {
        const params = new URLSearchParams({q: query, limit: 5});
        const response = await fetch('https://data.geopf.fr/geocodage/search?' + params);
        if (!response.ok) return;
        const data = await response.json();
        if (input.value.trim() !== query) return;
        for (const feature of data.features) {
          const label = feature.properties.label;
          if (label) suggestions.append(new Option(label, label));
        }
      } catch {
        // La saisie manuelle reste disponible sans le service d’adresses.
      }
    }, 300);
  });
})();
