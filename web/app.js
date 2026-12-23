(() => {
  'use strict';

  const el = id => document.getElementById(id);
  const $$ = sel => [...document.querySelectorAll(sel)];

  /* ============ Utilidades ============ */
  let falloAlmacenamiento = false;
  const safeStorage = {
    get(k, fb) {
      try {
        const value = localStorage.getItem(k);
        return value === null ? fb : JSON.parse(value);
      } catch {
        falloAlmacenamiento = true;
        return fb;
      }
    },
    set(k, v) {
      try {
        localStorage.setItem(k, JSON.stringify(v));
        return true;
      } catch {
        falloAlmacenamiento = true;
        return false;
      }
    }
  };

  const escaparHTML = s => s
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');

  const normalizar = s => s
    .toLowerCase()
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '');

  // Mapa de índices para resaltar coincidencias ignorando tildes
  function normalizarConMapa(str) {
    let norm = '';
    const map = [];
    for (let i = 0; i < str.length; i++) {
      const ch = str[i];
      const n = normalizar(ch);
      for (let j = 0; j < n.length; j++) {
        norm += n[j];
        map.push(i);
      }
    }
    return { norm, map };
  }

  function resaltarTexto(texto, palabras) {
    if (!palabras.length || !texto) return escaparHTML(texto);
    const { norm, map } = normalizarConMapa(texto);
    const rangos = [];

    for (const p of palabras) {
      if (!p) continue;
      let idx = 0;
      while ((idx = norm.indexOf(p, idx)) !== -1) {
        const start = map[idx];
        const end = map[idx + p.length - 1] + 1;
        rangos.push([start, end]);
        idx += p.length;
      }
    }
    if (!rangos.length) return escaparHTML(texto);

    // Fusionar rangos solapados
    rangos.sort((a, b) => a[0] - b[0]);
    const merged = [rangos[0]];
    for (let i = 1; i < rangos.length; i++) {
      const last = merged[merged.length - 1];
      if (rangos[i][0] <= last[1]) last[1] = Math.max(last[1], rangos[i][1]);
      else merged.push(rangos[i]);
    }

    let html = '';
    let pos = 0;
    for (const [s, e] of merged) {
      html += escaparHTML(texto.slice(pos, s));
      html += `<mark>${escaparHTML(texto.slice(s, e))}</mark>`;
      pos = e;
    }
    html += escaparHTML(texto.slice(pos));
    return html;
  }

  /* ============ Color determinista por categoría ============ */
  const PALETA_CAT = [
    '#ff8ec7', '#7de2ff', '#9dffb8', '#ffc37a', '#cbb2ff',
    '#ff9e9e', '#8fd3ff', '#f4a6ff', '#a8ffcb', '#ffd166',
    '#b8a8ff', '#ffa07a', '#7fffd4', '#f7b7d7', '#a0d8ef'
  ];
  function colorCategoria(nombre) {
    let h = 0;
    for (let i = 0; i < nombre.length; i++) h = (h * 31 + nombre.charCodeAt(i)) >>> 0;
    return PALETA_CAT[h % PALETA_CAT.length];
  }

  /* ============ Resaltado de sintaxis CLI ============ */
  const sintaxisGuardada = safeStorage.get('devpal:sintaxis', true);
  let resaltarSintaxis = typeof sintaxisGuardada === 'boolean' ? sintaxisGuardada : true;
  const RE_TOKEN = /("(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*')|(\|\||&&|[|><;])|(\s+)|(\S+)/g;

  const RE_PLACEHOLDER = /^(?:\$[A-Z_][A-Z0-9_]*|ID_[A-Z_]+|[A-Z]{2,}_[A-Z0-9_]+|nombre_[a-z0-9_]+|ruta_[a-z0-9_/]+|mi[_-][a-z0-9_]+|archivo\.[a-z0-9]+|base\.[a-z0-9]+|captura\.[a-z0-9]+|plan\.[a-z0-9]+|respaldo\.[a-z0-9]+|inventario\.[a-z0-9]+|sitio\.ya?ml|manifiestos?\/|paquete\/activity|URL_[A-Z_]+|HASH_COMMIT|TAG_BASE)/i;

  function escaparTokenYBuscar(texto, palabras) {
    return resaltarTexto(texto, palabras);
  }

  function resaltarComando(comando, palabras) {
    if (!resaltarSintaxis) return resaltarTexto(comando, palabras);

    let html = '';
    let esPrimero = true;
    let m;
    RE_TOKEN.lastIndex = 0;

    while ((m = RE_TOKEN.exec(comando)) !== null) {
      const [, str, op, ws, word] = m;
      if (ws) {
        html += ws;
        continue;
      }
      if (str) {
        html += `<span class="tok-str">${escaparTokenYBuscar(str, palabras)}</span>`;
        esPrimero = false;
        continue;
      }
      if (op) {
        html += `<span class="tok-op">${escaparTokenYBuscar(op, palabras)}</span>`;
        continue;
      }

      // word
      let cls = 'tok-sub';
      if (esPrimero) {
        cls = 'tok-cmd';
        esPrimero = false;
      } else if (/^--?[a-zA-Z0-9]/.test(word)) {
        cls = 'tok-flag';
      } else if (/^[a-z]+:\/\//i.test(word)) {
        cls = 'tok-url';
      } else if (RE_PLACEHOLDER.test(word)) {
        cls = 'tok-ph';
      } else if (word.includes('/') || word.includes('\\') || /\.(?:js|ts|py|dart|sh|json|ya?ml|md|go|rs|java|kt|php|rb|cs|swift|lua|c|cpp|h|sql|sqlite|apk|jar|png|jpg|log|txt|ini|tfplan)$/i.test(word)) {
        cls = 'tok-ph';
      }

      html += `<span class="${cls}">${escaparTokenYBuscar(word, palabras)}</span>`;
    }

    return html || escaparHTML(comando);
  }

  /* ============ Arte de fondo rotativo ============ */
  const arte = JSON.parse(el('arte').textContent || '{}');
  const fondos = Array.isArray(arte.fondos) ? arte.fondos : [];
  const logos = Array.isArray(arte.logos) ? arte.logos : [];
  const capas = $$('.fondo');
  const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;

  let turno = fondos.length ? Math.floor(Date.now() / 18000) % fondos.length : 0;
  let reloj = null;

  function mostrarArte() {
    if (fondos.length) {
      const capa = turno % 2;
      capas[capa].style.backgroundImage = `url("${fondos[turno % fondos.length]}")`;
      capas[capa].classList.add('visible');
      capas[1 - capa].classList.remove('visible');
    }
    if (logos.length) {
      const src = logos[turno % logos.length];
      el('logo').src = src;
      el('icono').href = src;
    }
  }

  function cambiarAnimacion() {
    clearInterval(reloj);
    if (el('animar').checked && !document.hidden && fondos.length > 1) {
      reloj = setInterval(() => { turno++; mostrarArte(); }, 18000);
    }
  }

  el('animar').checked = !reduceMotion;
  el('animar').onchange = cambiarAnimacion;
  document.addEventListener('visibilitychange', cambiarAnimacion);
  mostrarArte();
  cambiarAnimacion();

  // Opacidad del fondo
  const opacidadGuardada = safeStorage.get('devpal:opacidad', 32);
  const rangeOp = el('opacidadFondo');
  const outOp = el('opacidadValor');
  function aplicarOpacidad(v) {
    const clamped = Math.max(0, Math.min(60, Number(v) || 0));
    document.documentElement.style.setProperty('--bg-opacity', (clamped / 100).toFixed(2));
    outOp.textContent = `${clamped}%`;
    rangeOp.value = clamped;
  }
  aplicarOpacidad(Number.isFinite(opacidadGuardada) ? opacidadGuardada : 32);
  rangeOp.oninput = () => {
    aplicarOpacidad(rangeOp.value);
    if (!safeStorage.set('devpal:opacidad', Number(rangeOp.value))) avisarAlmacenamiento();
  };

  // Toggle sintaxis
  el('sintaxisToggle').checked = resaltarSintaxis;
  el('sintaxisToggle').onchange = () => {
    resaltarSintaxis = el('sintaxisToggle').checked;
    if (!safeStorage.set('devpal:sintaxis', resaltarSintaxis)) avisarAlmacenamiento();
    renderVentana();
  };

  // Cerrar popovers al hacer clic fuera
  document.addEventListener('pointerdown', e => {
    for (const d of $$('details')) {
      if (d.open && !d.contains(e.target)) d.open = false;
    }
  });

  /* ============ Carga de datos ============ */
  const filas = JSON.parse(el('datos').textContent || '[]').map(([grupo, comando, descripcion], i) => {
    const clave = `${grupo}::${comando}`;
    return {
      id: i,
      clave,
      grupo,
      comando,
      descripcion,
      color: colorCategoria(grupo),
      indice: normalizar(`${grupo} ${comando} ${descripcion}`)
    };
  });

  el('totalCatalogo').textContent = filas.length.toLocaleString('es');

  /* ============ Favoritos y recientes ============ */
  const clavesCatalogo = new Set(filas.map(fila => fila.clave));
  function leerClavesGuardadas(clave) {
    const guardadas = safeStorage.get(clave, []);
    if (!Array.isArray(guardadas)) {
      falloAlmacenamiento = true;
      return [];
    }
    return [...new Set(guardadas.filter(valor => typeof valor === 'string' && clavesCatalogo.has(valor)))];
  }
  let favoritos = new Set(leerClavesGuardadas('devpal:favs'));
  let recientes = leerClavesGuardadas('devpal:recientes').slice(0, 25);

  function guardarFavoritos() {
    if (!safeStorage.set('devpal:favs', [...favoritos])) avisarAlmacenamiento();
    el('favCount').textContent = favoritos.size;
  }
  function guardarRecientes() {
    if (!safeStorage.set('devpal:recientes', recientes)) avisarAlmacenamiento();
  }
  function agregarReciente(clave) {
    recientes = [clave, ...recientes.filter(c => c !== clave)].slice(0, 25);
    guardarRecientes();
  }
  /* ============ Estado de filtros ============ */
  const categorias = ['Todas', ...Array.from(new Set(filas.map(x => x.grupo))).sort((a, b) => a.localeCompare(b, 'es'))];
  const conteoPorCategoria = new Map();
  for (const f of filas) {
    conteoPorCategoria.set(f.grupo, (conteoPorCategoria.get(f.grupo) || 0) + 1);
  }

  let categoriaActual = 'Todas';
  let modoFiltro = 'todas'; // 'todas' | 'favoritos' | 'recientes'
  let palabrasBusqueda = [];
  let resultado = [];
  let indiceSeleccionado = 0;

  /* ============ Lista virtualizada ============ */
  const viewport = el('listaViewport');
  const track = el('listaTrack');
  const lista = el('lista');

  function obtenerRowHeight() {
    return matchMedia('(max-width: 700px)').matches ? 68 : 46;
  }

  let renderPendiente = false;
  function solicitarRender() {
    if (renderPendiente) return;
    renderPendiente = true;
    requestAnimationFrame(() => {
      renderPendiente = false;
      renderVentana();
    });
  }

  function renderVentana() {
    const rowH = obtenerRowHeight();
    const total = resultado.length;
    const scrollTop = viewport.scrollTop;
    const viewportH = viewport.clientHeight || 400;

    const primera = Math.max(0, Math.floor(scrollTop / rowH) - 4);
    const visibles = Math.ceil(viewportH / rowH) + 10;
    const ultima = Math.min(total, primera + visibles);

    track.style.height = `${total * rowH}px`;
    lista.style.height = `${total * rowH}px`;

    const frag = document.createDocumentFragment();

    for (let i = primera; i < ultima; i++) {
      const fila = resultado[i];
      const li = document.createElement('li');
      li.className = 'row-item' + (i === indiceSeleccionado ? ' activo' : '');
      li.style.top = `${i * rowH}px`;
      li.style.height = `${rowH}px`;

      const esActivo = i === indiceSeleccionado;
      const esFav = favoritos.has(fila.clave);

      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'row-main';
      btn.setAttribute('aria-pressed', String(esActivo));
      btn.setAttribute('aria-label', `${fila.grupo}: ${fila.comando}. ${fila.descripcion}`);

      // Columna herramienta
      const tool = document.createElement('span');
      tool.className = 'col-tool';
      const badge = document.createElement('span');
      badge.className = 'tool-badge';
      const dot = document.createElement('span');
      dot.className = 'cat-dot';
      dot.style.background = fila.color;
      dot.style.boxShadow = `0 0 6px ${fila.color}`;
      const toolTxt = document.createElement('span');
      toolTxt.className = 'cat-name';
      toolTxt.innerHTML = resaltarTexto(fila.grupo, palabrasBusqueda);
      badge.append(dot, toolTxt);
      tool.append(badge);

      // Columna comando
      const cmd = document.createElement('code');
      cmd.className = 'col-cmd';
      cmd.innerHTML = resaltarComando(fila.comando, palabrasBusqueda);

      // Columna descripción
      const desc = document.createElement('span');
      desc.className = 'col-desc';
      desc.innerHTML = resaltarTexto(fila.descripcion, palabrasBusqueda);

      // Estrella
      const fav = document.createElement('button');
      fav.type = 'button';
      fav.className = 'fav-btn' + (esFav ? ' es-fav' : '');
      fav.textContent = esFav ? '★' : '☆';
      fav.title = esFav ? 'Quitar de favoritos' : 'Añadir a favoritos';
      fav.setAttribute('aria-pressed', String(esFav));
      fav.setAttribute('aria-label', `${fav.title}: ${fila.comando}`);
      fav.onclick = ev => {
        ev.stopPropagation();
        toggleFavorito(fila.clave);
        viewport.focus({ preventScroll: true });
      };

      btn.append(tool, cmd, desc);
      btn.onclick = () => seleccionarIndice(i, true);

      li.append(btn, fav);
      frag.append(li);
    }

    lista.replaceChildren(frag);
  }

  viewport.addEventListener('scroll', solicitarRender, { passive: true });
  window.addEventListener('resize', solicitarRender);
  matchMedia('(max-width: 700px)').addEventListener('change', () => {
    renderVentana();
  });

  /* ============ Selección e inspector ============ */
  const inputEjemplo = el('ejemplo');
  const descEstado = el('estado');
  const badgeGrupo = el('badgeGrupo');
  const btnFav = el('btnFav');
  const btnFavIcon = el('btnFavIcon');
  const resetBtn = el('resetEjemplo');

  let comandoOriginalSeleccionado = '';
  let claveSeleccionada = '';
  let timeoutToast = null;
  let timeoutEtiquetaCopia = null;

  function seleccionarIndice(i, enfocarViewport = false) {
    if (!resultado.length) return;
    i = Math.max(0, Math.min(resultado.length - 1, i));
    indiceSeleccionado = i;

    // Actualizar clases sin re-renderizar todo si están visibles
    const rowH = obtenerRowHeight();
    const top = i * rowH;
    const bottom = top + rowH;
    if (top < viewport.scrollTop) {
      viewport.scrollTop = Math.max(0, top - rowH);
    } else if (bottom > viewport.scrollTop + viewport.clientHeight) {
      viewport.scrollTop = bottom - viewport.clientHeight + rowH;
    }

    actualizarInspector(resultado[i], true);
    renderVentana();

    if (enfocarViewport) viewport.focus({ preventScroll: true });
  }

  function actualizarInspector(fila, resetInput) {
    if (!fila) {
      inputEjemplo.value = '';
      comandoOriginalSeleccionado = '';
      claveSeleccionada = '';
      descEstado.textContent = 'Sin resultados.';
      badgeGrupo.textContent = '—';
      badgeGrupo.style.borderColor = '';
      badgeGrupo.style.color = '';
      el('copiar').disabled = true;
      btnFav.disabled = true;
      btnFav.classList.remove('es-fav');
      btnFav.setAttribute('aria-pressed', 'false');
      btnFav.setAttribute('aria-label', 'Marcar como favorito');
      btnFav.title = 'Marcar como favorito (F)';
      btnFavIcon.textContent = '☆';
      resetBtn.hidden = true;
      return;
    }

    claveSeleccionada = fila.clave;
    comandoOriginalSeleccionado = fila.comando;

    if (resetInput) {
      inputEjemplo.value = fila.comando;
      resetBtn.hidden = true;
    }

    descEstado.textContent = fila.descripcion;
    descEstado.classList.remove('copiado');

    badgeGrupo.textContent = fila.grupo;
    badgeGrupo.style.borderColor = fila.color;
    badgeGrupo.style.color = fila.color;

    const esFav = favoritos.has(fila.clave);
    btnFav.classList.toggle('es-fav', esFav);
    btnFavIcon.textContent = esFav ? '★' : '☆';
    btnFav.setAttribute('aria-pressed', String(esFav));
    btnFav.setAttribute('aria-label', esFav ? 'Quitar de favoritos' : 'Marcar como favorito');
    btnFav.title = esFav ? 'Quitar de favoritos (F)' : 'Marcar como favorito (F)';
    btnFav.disabled = false;
    el('copiar').disabled = false;
  }

  inputEjemplo.addEventListener('input', () => {
    resetBtn.hidden = inputEjemplo.value === comandoOriginalSeleccionado;
  });

  resetBtn.onclick = () => {
    inputEjemplo.value = comandoOriginalSeleccionado;
    resetBtn.hidden = true;
    inputEjemplo.focus();
  };

  function toggleFavorito(clave) {
    if (favoritos.has(clave)) favoritos.delete(clave);
    else favoritos.add(clave);
    guardarFavoritos();

    if (modoFiltro === 'favoritos') {
      filtrar(false);
    } else {
      const actual = resultado[indiceSeleccionado];
      if (actual && actual.clave === clave) actualizarInspector(actual, false);
      renderVentana();
    }
  }

  btnFav.onclick = () => {
    if (claveSeleccionada) toggleFavorito(claveSeleccionada);
  };

  /* ============ Filtrado ============ */
  function filtrar(resetScroll = true, clavePreferida = null) {
    const claveActual = clavePreferida
      || (!resetScroll ? resultado[indiceSeleccionado]?.clave : null);
    const q = el('buscar').value.trim();
    palabrasBusqueda = normalizar(q).split(/\s+/).filter(Boolean);

    resultado = filas.filter(x => {
      if (categoriaActual !== 'Todas' && x.grupo !== categoriaActual) return false;
      if (modoFiltro === 'favoritos' && !favoritos.has(x.clave)) return false;
      if (modoFiltro === 'recientes' && !recientes.includes(x.clave)) return false;
      return palabrasBusqueda.every(p => x.indice.includes(p));
    });

    if (modoFiltro === 'recientes') {
      const orden = new Map(recientes.map((c, idx) => [c, idx]));
      resultado.sort((a, b) => (orden.get(a.clave) ?? 9999) - (orden.get(b.clave) ?? 9999));
    }

    el('limpiarBuscar').hidden = !q;

    if (resetScroll) {
      viewport.scrollTop = 0;
      indiceSeleccionado = 0;
    } else {
      const preferida = claveActual ? resultado.findIndex(fila => fila.clave === claveActual) : -1;
      indiceSeleccionado = preferida >= 0
        ? preferida
        : Math.min(indiceSeleccionado, Math.max(0, resultado.length - 1));
    }

    actualizarContadores();
    actualizarInspector(resultado[indiceSeleccionado] || null, true);
    renderVentana();
  }

  function actualizarContadores() {
    const total = resultado.length;
    if (!total) {
      el('cuenta').textContent = '0 coincidencias';
      el('antes').disabled = true;
      el('despues').disabled = true;
      return;
    }
    const pos = indiceSeleccionado + 1;
    el('cuenta').textContent = `${pos.toLocaleString('es')} de ${total.toLocaleString('es')} coincidencias`;
    el('antes').disabled = indiceSeleccionado <= 0;
    el('despues').disabled = indiceSeleccionado >= total - 1;
  }

  /* ============ Categorías popover ============ */
  function listarCategorias() {
    const cont = el('grupo');
    const filtro = normalizar(el('buscaGrupo').value);
    cont.replaceChildren();

    const visibles = categorias.filter(g => normalizar(g).includes(filtro));

    for (const nombre of visibles) {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.setAttribute('role', 'option');
      btn.setAttribute('aria-selected', String(nombre === categoriaActual));

      const dot = document.createElement('span');
      dot.className = 'cat-dot';
      const col = nombre === 'Todas' ? '#ffabd0' : colorCategoria(nombre);
      dot.style.background = col;

      const name = document.createElement('span');
      name.className = 'cat-name';
      name.textContent = nombre;

      const count = document.createElement('span');
      count.className = 'cat-count';
      count.textContent = nombre === 'Todas'
        ? filas.length.toLocaleString('es')
        : (conteoPorCategoria.get(nombre) || 0).toLocaleString('es');

      btn.append(dot, name, count);
      btn.onclick = () => elegirCategoria(nombre);
      cont.append(btn);
    }

    if (!visibles.length) {
      const vacio = document.createElement('p');
      vacio.className = 'vacio';
      vacio.textContent = 'Sin categorías parecidas.';
      cont.append(vacio);
    }

    cont.querySelector('[aria-selected="true"]')?.scrollIntoView({ block: 'nearest' });
  }

  function elegirCategoria(nombre) {
    categoriaActual = nombre;
    el('categoriaActual').textContent = nombre;
    el('categorias').open = false;
    filtrar();
    el('buscar').focus();
  }

  const detailsCat = el('categorias');
  detailsCat.ontoggle = () => {
    if (detailsCat.open) {
      listarCategorias();
      el('buscaGrupo').focus();
      el('buscaGrupo').select();
    } else {
      el('buscaGrupo').value = '';
    }
  };

  el('buscaGrupo').oninput = listarCategorias;
  el('buscaGrupo').onkeydown = e => {
    if (e.key === 'Enter') {
      e.preventDefault();
      const primera = el('grupo').querySelector('button');
      if (primera) elegirCategoria(primera.querySelector('.cat-name').textContent);
    } else if (e.key === 'ArrowDown') {
      e.preventDefault();
      el('grupo').querySelector('button')?.focus();
    } else if (e.key === 'Escape') {
      e.preventDefault();
      detailsCat.open = false;
      detailsCat.querySelector('summary').focus();
    }
  };

  el('grupo').onkeydown = e => {
    const botones = [...el('grupo').querySelectorAll('button')];
    const i = botones.indexOf(document.activeElement);
    if (e.key === 'ArrowDown') {
      e.preventDefault();
      botones[Math.min(i + 1, botones.length - 1)]?.focus();
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      (i <= 0 ? el('buscaGrupo') : botones[i - 1]).focus();
    } else if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault();
      if (i >= 0) elegirCategoria(botones[i].querySelector('.cat-name').textContent);
    } else if (e.key === 'Escape') {
      e.preventDefault();
      detailsCat.open = false;
      detailsCat.querySelector('summary').focus();
    }
  };

  /* ============ Chips de filtro rápido ============ */
  const chips = $$('.chip');
  function activarModo(modo) {
    modoFiltro = modo;
    chips.forEach(c => c.classList.toggle('activo', c.dataset.modo === modo));
    filtrar();
  }
  chips.forEach(c => {
    c.onclick = () => activarModo(c.dataset.modo);
  });

  /* ============ Copiar ============ */
  const toast = el('toast');

  function mostrarToast(msg, advertencia = false) {
    toast.textContent = msg;
    toast.classList.toggle('toast--warning', advertencia);
    toast.classList.add('visible');
    clearTimeout(timeoutToast);
    timeoutToast = setTimeout(() => toast.classList.remove('visible'), 2000);
  }

  let avisoStorageMostrado = false;
  function avisarAlmacenamiento() {
    if (avisoStorageMostrado) return;
    avisoStorageMostrado = true;
    descEstado.textContent = 'El navegador no permitió guardar preferencias; favoritos y ajustes solo durarán esta sesión.';
    mostrarToast('No se pudieron guardar las preferencias.', true);
  }

  async function copiar() {
    const val = inputEjemplo.value;
    if (!val.trim()) return;

    let copiado = false;
    let errorPortapapeles = null;
    if (typeof navigator.clipboard?.writeText === 'function') {
      try {
        await navigator.clipboard.writeText(val);
        copiado = true;
      } catch (error) {
        errorPortapapeles = error;
      }
    }

    if (!copiado && typeof document.execCommand === 'function') {
      inputEjemplo.focus();
      inputEjemplo.select();
      try {
        copiado = document.execCommand('copy');
      } catch (error) {
        errorPortapapeles = error;
      }
    }

    if (!copiado) {
      inputEjemplo.focus();
      inputEjemplo.select();
      descEstado.textContent = 'No se pudo copiar automáticamente. El comando quedó seleccionado para copiarlo manualmente.';
      descEstado.classList.remove('copiado');
      mostrarToast('Copia manualmente el comando seleccionado.', true);
      if (errorPortapapeles) console.warn('Falló la copia al portapapeles.', errorPortapapeles);
      return;
    }

    feedbackCopiado('Copiado al portapapeles ✓');
  }

  function feedbackCopiado(texto) {
    descEstado.textContent = texto;
    descEstado.classList.add('copiado');
    mostrarToast('Comando copiado ✓');
    el('copiarLabel').textContent = '¡Copiado!';
    clearTimeout(timeoutEtiquetaCopia);
    timeoutEtiquetaCopia = setTimeout(() => { el('copiarLabel').textContent = 'Copiar'; }, 1500);

    if (claveSeleccionada) {
      const editado = inputEjemplo.value;
      const claveCopiada = claveSeleccionada;
      agregarReciente(claveSeleccionada);
      if (modoFiltro === 'recientes') {
        filtrar(false, claveCopiada);
        inputEjemplo.value = editado;
        resetBtn.hidden = editado === comandoOriginalSeleccionado;
      }
    }
  }

  el('copiar').onclick = copiar;

  /* ============ Eventos de búsqueda y botones ============ */
  let debounceBuscar = null;
  el('buscar').oninput = () => {
    clearTimeout(debounceBuscar);
    debounceBuscar = setTimeout(() => filtrar(), 60);
  };

  el('limpiarBuscar').onclick = () => {
    el('buscar').value = '';
    filtrar();
    el('buscar').focus();
  };

  el('antes').onclick = () => seleccionarIndice(indiceSeleccionado - 1, true);
  el('despues').onclick = () => seleccionarIndice(indiceSeleccionado + 1, true);

  inputEjemplo.addEventListener('keydown', e => {
    if (e.key === 'Enter') {
      e.preventDefault();
      copiar();
    }
  });

  /* ============ Teclado global ============ */
  document.addEventListener('keydown', e => {
    const target = e.target;
    const enElemento = target instanceof Element;
    const enInput = enElemento && target.matches('input, textarea, select, [contenteditable]');
    const enFila = enElemento && target.closest('.row-main');
    const enOtroBoton = enElemento && target.closest('button, summary') && !enFila;

    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
      e.preventDefault();
      el('buscar').focus();
      el('buscar').select();
      return;
    }

    if (e.key === '/' && !enInput) {
      e.preventDefault();
      el('buscar').focus();
      return;
    }

    if (e.key === 'Escape') {
      if (target === el('buscar') && el('buscar').value) {
        el('buscar').value = '';
        filtrar();
      } else if (enInput) {
        target.blur();
      }
      return;
    }

    if (enInput) return;
    if (e.key === 'Enter' && (target === viewport || enFila)) {
      e.preventDefault();
      copiar();
      return;
    }
    if (enOtroBoton) return;

    if (e.key === 'ArrowDown') {
      e.preventDefault();
      seleccionarIndice(indiceSeleccionado + 1, false);
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      seleccionarIndice(indiceSeleccionado - 1, false);
    } else if (e.key === 'PageDown') {
      e.preventDefault();
      seleccionarIndice(indiceSeleccionado + 10, false);
    } else if (e.key === 'PageUp') {
      e.preventDefault();
      seleccionarIndice(indiceSeleccionado - 10, false);
    } else if (e.key === 'Home') {
      e.preventDefault();
      seleccionarIndice(0, false);
    } else if (e.key === 'End') {
      e.preventDefault();
      seleccionarIndice(resultado.length - 1, false);
    } else if (e.key.toLowerCase() === 'f' && claveSeleccionada) {
      e.preventDefault();
      toggleFavorito(claveSeleccionada);
    } else if (e.key.toLowerCase() === 'r') {
      e.preventDefault();
      el('animar').checked = !el('animar').checked;
      cambiarAnimacion();
    }
  });

  /* ============ Inicialización ============ */
  listarCategorias();
  filtrar();
  if (falloAlmacenamiento) avisarAlmacenamiento();
  guardarFavoritos();
})();