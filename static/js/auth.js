'use strict';

document.querySelectorAll('[data-toggle-password]').forEach(button => {
    button.addEventListener('click', () => {
        const input = document.getElementById(button.dataset.togglePassword);
        if (!input) return;
        const visible = input.type === 'password';
        input.type = visible ? 'text' : 'password';
        button.setAttribute('aria-pressed', visible);
        if (button.classList.contains('show-password')) button.lastChild.textContent = visible ? ' Ocultar' : ' Mostrar';
        button.setAttribute('aria-label', visible ? 'Ocultar senha' : 'Mostrar senha');
    });
});

document.querySelectorAll('[data-password-pair]').forEach(form => {
    const senha = form.elements.namedItem('senha');
    const confirmacao = form.elements.namedItem('confirmar_senha');
    const validatePair = () => {
        confirmacao.setCustomValidity(senha.value !== confirmacao.value ? 'As senhas precisam ser iguais.' : '');
    };
    senha.addEventListener('input', validatePair);
    confirmacao.addEventListener('input', validatePair);
    form.addEventListener('submit', event => {
        validatePair();
        if (!form.checkValidity()) {
            event.preventDefault();
            form.reportValidity();
        }
    });
});

document.querySelectorAll('form[data-confirm]').forEach(form => {
    form.addEventListener('submit', event => {
        if (!window.confirm(form.dataset.confirm)) event.preventDefault();
    });
});

document.querySelectorAll('input[type=password]').forEach(input => {
    function caps(event) {
        const aviso = input.form.querySelector('.caps');
        aviso.hidden = !event.getModifierState?.('CapsLock');
    }
    for (const evento of ['keydown','keyup','blur']) input.addEventListener(evento,caps);
});
document.querySelectorAll('img[data-fallback]').forEach(img => {
    function fallback() {
        img.closest('a')?.removeAttribute('href');
        img.alt = 'Foto indisponível';
        img.src = '/static/images/default_avatar.png';
    }
    if (img.complete && !img.naturalWidth) fallback();
    else img.addEventListener('error',fallback,{once:true});
});

