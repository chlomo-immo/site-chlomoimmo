/* Biens en direct depuis le flux Unity (lecture seule).
   Si le flux ne répond pas, la sélection statique déjà présente dans la page reste affichée. */
(function () {
  var FLUX = 'https://unityrealestategroup.com/feed/chlomo.json';
  var QUARTIERS = {
    'רמת חן': 'Ramat Hen', 'עיר ימים': 'Ir Yamim', 'אגמים': 'Agamim', 'רמת פולג': 'Ramat Poleg',
    'פארק הים': 'Park HaYam', 'נוף הטיילת': 'Nof HaTayelet', 'גלי ים': 'Galei Yam', 'קריית השרון': 'Kiryat HaSharon',
    'קרית השרון': 'Kiryat HaSharon', 'פרדס הגדוד': 'Pardes HaGdud', 'עין התכלת': 'Ein HaTchelet', 'נוף השרון': 'Nof HaSharon',
    'מרכז העיר': 'Centre-ville', 'כיכר': 'Kikar (centre)', 'נאות שקד': 'Neot Shaked', 'נאות גנים': 'Neot Ganim',
    'קרית נורדאו': 'Kiryat Nordau', 'קריית נורדאו': 'Kiryat Nordau', 'דורה': 'Dora', 'נת 600': 'Nat 600', 'כפר יונה': 'Kfar Yona'
  };
  var TYPES = {
    'נכס יוקרה': 'Bien de prestige', 'פנטהאוז': 'Penthouse', 'מיני פנטהאוז': 'Mini-penthouse', 'דירה': 'Appartement',
    'דירת גן': 'Rez-de-jardin', 'בית פרטי / קוטג': 'Maison / cottage', "בית פרטי / קוטג'": 'Maison / cottage', 'משרדים': 'Bureaux'
  };
  function quartier(q) {
    if (!q) return 'Netanya';
    for (var k in QUARTIERS) if (q.indexOf(k) !== -1) return QUARTIERS[k];
    return q;
  }
  function typeFr(t) {
    if (!t || !t.length) return '';
    var noms = t.map(function (x) { return TYPES[x] || x; }).filter(function (x) { return x !== 'Bien de prestige'; });
    return noms[0] || 'Bien de prestige';
  }
  function statut(b) {
    var s = b.status || [];
    if (s.indexOf('sold') !== -1) return 'vendu';
    if (s.indexOf('for_rent') !== -1) return 'location';
    if (s.indexOf('for_sale') !== -1) return 'vente';
    return '';
  }
  function prix(b, st) {
    if (st === 'vendu') return 'Vendu';
    if (!b.price_ils) return 'Prix sur demande';
    var p = Number(b.price_ils).toLocaleString('fr-FR').replace(/ | /g, ' ') + ' ₪';
    return st === 'location' ? p + ' / mois' : p;
  }
  function esc(t) { return String(t == null ? '' : t).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function carte(b) {
    var st = statut(b), q = quartier(b.neighborhood), titre = b.title_fr || b.title, ty = typeFr(b.type);
    var specs = [b.rooms ? b.rooms + ' pièces' : '', b.surface_m2 ? b.surface_m2 + ' m²' : '', b.floor ? 'étage ' + b.floor : ''].filter(Boolean).join(' · ');
    var px = prix(b, st);
    var msg = encodeURIComponent('Bonjour Chlomo,\nJ\'ai vu ce bien sur votre site internet :\n' + titre + ' – ' + q + ' – ' + px + '\nPouvez-vous me donner plus d\'informations ?');
    var badge = st === 'vendu' ? '<span class="badge-vendu">Vendu</span>' : (st === 'location' ? '<span class="badge-vendu badge-location">À louer</span>' : '');
    var photo = (b.photos && b.photos[0]) || '/images/netanya-vue-balcon-1000.jpg';
    var action = st === 'vendu' ? '' : '<a class="btn btn-violet btn-petit" href="https://wa.me/972535333122?text=' + msg + '" rel="noopener" target="_blank">Ce bien m’intéresse</a>';
    return '<article class="bien' + (st === 'vendu' ? ' bien-vendu' : '') + '"><div class="bien-photo">' + badge +
      '<img src="' + esc(photo) + '" alt="' + esc(titre) + ', ' + esc(q) + '" width="758" height="480" loading="lazy" decoding="async"></div>' +
      '<div class="bien-corps"><p class="bien-lieu">' + esc(q) + (ty ? ' · ' + esc(ty) : '') + '</p><h3>' + esc(titre) + '</h3>' +
      '<p class="bien-specs">' + esc(specs) + '</p><p class="bien-prix' + (st === 'vendu' ? ' vendu-txt' : '') + '">' + esc(px) + '</p>' +
      '<div class="bien-actions">' + action + '<a class="bien-detail" href="' + esc(b.url_fr || b.url) + '" rel="noopener" target="_blank">Photos et détails</a></div></div></article>';
  }
  /* Sélection de Chlomo : seuls ces biens s'affichent (ordre = ordre d'affichage).
     Prix, photos et statut viennent du flux, donc se mettent à jour tout seuls. */
  var SELECTION = [19689, 23442, 23625, 22791, 23585, 20589, 23591, 21502,
                   23862, 23483, 21383, 23604, 21511, 19823, 21517, 23517];
  function charger(fn) {
    fetch(FLUX, { cache: 'no-cache' }).then(function (r) { if (!r.ok) throw 0; return r.json(); })
      .then(function (d) {
        var parId = {};
        (d.properties || []).forEach(function (b) { parId[b.id] = b; });
        var l = SELECTION.map(function (id) { return parId[id]; })
          .filter(function (b) { return b && (statut(b) === 'vente' || statut(b) === 'vendu') && (b.photos || []).length; });
        if (l.length) fn(l);
      }).catch(function () {});
  }

  /* Accueil : les 3 biens de la sélection mis à jour le plus récemment */
  var accueil = document.getElementById('biens-accueil');
  if (accueil) charger(function (l) {
    var v = l.filter(function (b) { return statut(b) === 'vente'; })
      .sort(function (a, b) { return (b.updated_at || '').localeCompare(a.updated_at || ''); }).slice(0, 3);
    if (v.length === 3) accueil.innerHTML = v.map(carte).join('');
  });

  /* Page Biens : toute la sélection, biens vendus à la fin */
  var liste = document.getElementById('biens-liste');
  if (liste) charger(function (l) {
    var r = l.filter(function (b) { return statut(b) === 'vente'; }).concat(l.filter(function (b) { return statut(b) === 'vendu'; }));
    liste.innerHTML = r.map(carte).join('');
    var note = document.querySelector('.note-prix');
    if (note) note.textContent = 'Prix mis à jour automatiquement. Disponibilités sous réserve : confirmez avec moi avant toute visite.';
  });
})();
