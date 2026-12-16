{
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const D = JSON.parse($('#dados').textContent);
  const T = D.t;

  /* Idioma: guarda a escolha de quem troca pelo botão */
  $('.idioma').addEventListener('click', ev => {
    try { localStorage.setItem('idioma', ev.currentTarget.hreflang === 'en' ? 'en' : 'pt'); } catch (_) {}
  });

  /* Menu: marca a seção visível */
  const menu = $$('.topo nav a');
  const vistas = new IntersectionObserver(itens => itens.forEach(i => {
    const a = menu.find(m => m.hash === '#' + i.target.id);
    if (!i.isIntersecting) return a.removeAttribute('aria-current');
    a.setAttribute('aria-current', 'true');
    // no celular o menu rola de lado: mantém o item atual visível
    a.parentNode.scrollTo({ left: a.offsetLeft - a.parentNode.offsetLeft - 60 });
  }), { rootMargin: '-45% 0px -50%' });
  menu.forEach(a => vistas.observe($(a.hash)));

  /* Copiar referência, BibTeX ou e-mail */
  document.addEventListener('click', async ev => {
    const b = ev.target.closest('[data-copiar]');
    if (!b) return;
    b.dataset.rotulo ??= b.textContent;
    let msg = T.copiado;
    try { await navigator.clipboard.writeText(b.dataset.copiar); } catch (_) { msg = T.copia_falhou; }
    b.textContent = msg;
    $('#aviso').textContent = msg;
    clearTimeout(b._t);
    b._t = setTimeout(() => { b.textContent = b.dataset.rotulo; $('#aviso').textContent = ''; }, 1800);
  });

  /* Publicações: filtro por tipo e busca sem acento */
  const limpa = s => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
  const pubs = $$('.pub').map(el => ({ el, tipo: el.dataset.tipo, texto: limpa(el.dataset.busca), ano: $('.ano', el).textContent }));
  const filtros = $('.filtros'), busca = $('#busca');
  const filtra = () => {
    const tipo = $('[name=tipo]:checked').value;
    const termos = limpa(busca.value).split(/\s+/).filter(Boolean);
    let anterior = null;
    for (const p of pubs) {
      const ok = (tipo === 'todos' || p.tipo === tipo) && termos.every(x => p.texto.includes(x));
      p.el.hidden = !ok;
      if (!ok) continue;
      p.el.classList.toggle('repete', p.ano === anterior);
      anterior = p.ano;
    }
    $('.vazio').hidden = anterior !== null;
  };
  filtros.addEventListener('input', filtra);
  filtros.addEventListener('submit', ev => ev.preventDefault());
  $('.limpar').addEventListener('click', () => {
    busca.value = '';
    $('[name=tipo][value=todos]').checked = true;
    filtra();
    busca.focus();
  });
  filtra();

  /* Cem eleitores */
  const jogo = $('.jogo'), area = $('.multidao'), faixa = $('#palpite'), saida = $('output', jogo);
  const resultado = $('.resultado'), avancar = $('.avancar'), ler = $('.ler'), controles = $('.controles');
  const num = new Intl.NumberFormat(D.lang, { minimumFractionDigits: 1, maximumFractionDigits: 1 });
  const troca = (s, o) => s.replace(/\{(\w)\}/g, (_, k) => o[k]);
  const ns = 'http://www.w3.org/2000/svg';
  // Sequência fixa de números "aleatórios", para a multidão ser sempre a mesma
  let semente = 7;
  const sorteio = () => (semente = (semente * 16807) % 2147483647) / 2147483647;
  const pessoas = Array.from({ length: 100 }, () => {
    const s = document.createElementNS(ns, 'svg');
    s.setAttribute('viewBox', '0 0 20 34');
    s.setAttribute('aria-hidden', 'true');
    const c = document.createElementNS(ns, 'path');
    c.setAttribute('d', 'M10 0a5 5 0 0 1 0 10a5 5 0 0 1 0-10zM6.5 11.5h7a5 5 0 0 1 5 5V24a1.8 1.8 0 0 1-3.6 0v-5.5h-.6V32a2 2 0 0 1-4 0v-8h-.6v8a2 2 0 0 1-4 0V18.5h-.6V24a1.8 1.8 0 0 1-3.6 0v-7.5a5 5 0 0 1 5-5z');
    s.append(c);
    return { s, dx: sorteio() - .5, dy: sorteio() - .5, t: .9 + sorteio() * .2, x0: sorteio(), y0: sorteio() };
  });
  area.append(...pessoas.map(p => p.s));

  let passo = 0, fase = 'palpite', chegou = false;

  const desenha = () => {
    const W = area.clientWidth;
    if (!W) return;
    const largo = W >= 720;
    const porColuna = 5, colunas = largo ? 20 : 10;
    const vao = fase === 'resposta' ? (largo ? W * .03 : 16) : 0;
    const religiao = fase === 'religiao';
    const cel = religiao && largo ? W / 23.4 : (W - (largo ? (W * .03) : 0)) / colunas;
    const alt = largo ? Math.min(cel * 1.55, 88) : cel * 1.34;
    const w = Math.min(cel * .72, alt * (largo ? .56 : .49));
    const n = fase === 'resposta' ? Math.round(D.perguntas[passo].v) : +faixa.value;
    const pos = [];
    let H = 0;
    $$('.grupo', area).forEach(g => g.remove());

    if (religiao) {
      let k = 0, col = 0, y = 0;
      for (const r of D.religioes) {
        const g = document.createElement('p');
        g.className = 'grupo';
        const b = document.createElement('b');
        b.textContent = num.format(r.v) + '%';
        g.append(b, r.nome);
        area.append(g);
        if (largo) {
          const cols = Math.ceil(r.n / porColuna);
          g.style.transform = `translate(${col * cel}px, ${alt * porColuna + 10}px)`;
          g.style.width = (cols + .6) * cel + 'px';
          for (let i = 0; i < r.n; i++) pos[k++] = [(col + Math.floor(i / porColuna)) * cel, (i % porColuna) * alt, r.ev];
          col += cols + .8;
          H = Math.max(H, alt * porColuna + 10 + g.offsetHeight);
        } else {
          g.style.transform = `translate(0, ${y}px)`;
          g.style.width = '100%';
          y += g.offsetHeight + 8;
          for (let i = 0; i < r.n; i++) pos[k++] = [(i % colunas) * cel, y + Math.floor(i / colunas) * alt, r.ev];
          y += Math.ceil(r.n / colunas) * alt + 18;
          H = y;
        }
      }
    } else {
      for (let k = 0; k < 100; k++) {
        const sim = k < n;
        if (largo) pos[k] = [Math.floor(k / porColuna) * cel + (sim ? 0 : vao), (k % porColuna) * alt, sim];
        else pos[k] = [(k % colunas) * cel, Math.floor(k / colunas) * alt + (sim ? 0 : vao), sim];
      }
      // a altura já reserva o espaço da separação, para a página não pular
      H = largo ? alt * porColuna : alt * 10 + 16;
    }

    area.style.height = H + 'px';
    pessoas.forEach((p, k) => {
      let [x, y, sim] = pos[k];
      x += (cel - w) / 2 + p.dx * cel * .16;
      y += p.dy * alt * .1;
      if (!chegou) { x = p.x0 * (W - w); y = p.y0 * (H - alt); }
      p.s.style.width = w + 'px';
      p.s.style.height = w * 1.7 + 'px';
      p.s.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px) scale(${p.t.toFixed(2)})`;
      p.s.classList.toggle('sim', sim && fase !== 'palpite');
      p.s.classList.toggle('palpite', sim && fase === 'palpite');
    });
    area.setAttribute('aria-label', religiao
      ? D.religioes.map(r => `${r.nome}: ${num.format(r.v)}%`).join('. ')
      : troca(T.el_aria, { n }));
    saida.textContent = faixa.value;
  };

  const mostra = () => {
    const q = D.perguntas[passo];
    const religiao = fase === 'religiao';
    jogo.classList.toggle('palpitando', fase === 'palpite');
    controles.hidden = fase !== 'palpite';
    ler.hidden = !religiao;
    $('.passo').hidden = $('.pergunta').hidden = religiao;
    $('.passo').textContent = troca(T.el_passo, { n: passo + 1, t: D.perguntas.length });
    $('.pergunta').textContent = q.q;
    resultado.className = 'resultado' + (religiao ? ' final' : '');
    resultado.replaceChildren();
    if (fase === 'palpite') avancar.textContent = T.el_conferir;
    if (fase === 'resposta') {
      const v = document.createElement('p'), c = document.createElement('p');
      v.className = 'valor';
      v.textContent = num.format(q.v) + '%';
      const g = +faixa.value, dif = g - q.v;
      c.textContent = (Math.abs(dif) < 1 ? T.el_acertou : troca(dif > 0 ? T.el_mais : T.el_menos, { g })) + ' ' + q.c;
      resultado.append(v, c);
      avancar.textContent = passo + 1 < D.perguntas.length ? T.el_proxima : T.el_religiao;
    }
    if (religiao) {
      const h = document.createElement('h3'), c = document.createElement('p');
      h.textContent = T.el_fim_t;
      c.textContent = T.el_fim;
      resultado.append(h, c);
      avancar.textContent = T.el_de_novo;
    }
    desenha();
  };

  avancar.addEventListener('click', () => {
    if (fase === 'palpite') fase = 'resposta';
    else if (fase === 'resposta' && passo + 1 < D.perguntas.length) { passo++; fase = 'palpite'; faixa.value = 50; }
    else if (fase === 'resposta') fase = 'religiao';
    else { passo = 0; fase = 'palpite'; faixa.value = 50; }
    mostra();
    if (fase === 'palpite') $('.pergunta').focus({ preventScroll: true });
  });
  faixa.addEventListener('input', desenha);

  // Também dá para escolher o palpite tocando ou arrastando sobre a multidão
  const aponta = ev => {
    if (fase !== 'palpite') return;
    const r = area.getBoundingClientRect();
    const fx = (ev.clientX - r.left) / r.width, fy = (ev.clientY - r.top) / r.height;
    const v = r.width >= 720 ? fx * 100 : Math.floor(fy * 10) * 10 + fx * 10;
    faixa.value = Math.max(0, Math.min(100, Math.round(v)));
    desenha();
  };
  area.addEventListener('pointerdown', ev => {
    aponta(ev);
    if (ev.pointerType === 'mouse') area.setPointerCapture(ev.pointerId);
  });
  area.addEventListener('pointermove', ev => { if (ev.buttons) aponta(ev); });

  jogo.hidden = false;
  mostra();
  // As pessoas começam espalhadas e se organizam quando a seção aparece
  const entrada = new IntersectionObserver(([i]) => {
    if (!i.isIntersecting) return;
    entrada.disconnect();
    chegou = true;
    desenha();
  }, { threshold: .35 });
  entrada.observe(area);
  let largura = area.clientWidth;
  const tamanho = new ResizeObserver(() => {
    if (area.clientWidth !== largura) { largura = area.clientWidth; desenha(); }
  });
  tamanho.observe(area);
}
