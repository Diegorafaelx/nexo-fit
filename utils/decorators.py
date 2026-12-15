from functools import wraps
from flask import g, session, abort, redirect, url_for, request


def login_required(view):
    @wraps(view)
    def protected(*args, **kwargs):
        if not g.usuario:
            if request.method == 'GET' and request.accept_mimetypes.accept_html:
                return redirect(url_for('auth.login'))
            abort(401)
        return view(*args, **kwargs)
    return protected


def admin_required(view):
    @wraps(view)
    @login_required
    def protected(*args, **kwargs):
        if session.get('role') != 'admin' or g.usuario['role'] != 'admin':
            abort(403)
        return view(*args, **kwargs)
    return protected
