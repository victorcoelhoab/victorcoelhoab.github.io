{
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const T = JSON.parse($('#dados').textContent);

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
}
