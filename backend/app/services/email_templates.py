# Fichier : backend/app/services/email_templates.py

from html import escape


def email_verification_text(
    first_name: str,
    verification_url: str,
) -> str:
    """Construit la version texte du message de vÃ©rification."""

    name = first_name.strip() or "Utilisateur"

    return f"""
Bonjour {name},

Bienvenue sur D-CARE.

Pour vÃ©rifier votre adresse e-mail, veuillez ouvrir le lien suivant :

{verification_url}

Ce lien est valable pendant 30 minutes.

Si vous n'avez pas crÃ©Ã© de compte sur D-CARE, ignorez ce message.

L'Ã©quipe D-CARE
""".strip()


def email_verification_html(
    first_name: str,
    verification_url: str,
) -> str:
    """Construit la version HTML du message de vÃ©rification."""

    name = escape(first_name.strip() or "Utilisateur")
    url = escape(verification_url, quote=True)

    return f"""
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>VÃ©rification de votre adresse e-mail</title>
</head>
<body style="margin:0;padding:24px;background:#f4f6f8;
             font-family:Arial,sans-serif;color:#263238;">
    <div style="max-width:560px;margin:30px auto;background:#ffffff;
                padding:32px;border-radius:12px;">
        <h1 style="color:#176b60;">Bienvenue sur D-CARE</h1>

        <p>Bonjour {name},</p>

        <p>
            Merci d'avoir crÃ©Ã© un compte sur D-CARE.
            Pour continuer, veuillez vÃ©rifier votre adresse e-mail.
        </p>

        <p style="margin:30px 0;">
            <a href="{url}"
               style="background:#176b60;color:#ffffff;
                      padding:14px 22px;text-decoration:none;
                      border-radius:6px;display:inline-block;">
                Vérifier mon adresse e-mail
            </a>
        </p>

        <p>
            Ce lien est valable pendant <strong>30 minutes</strong>.
        </p>

        <p>
            Si le bouton ne fonctionne pas, copiez ce lien dans
            votre navigateur :
        </p>

        <p style="word-break:break-all;">{url}</p>

        <p>
            Si vous n'avez pas créer de compte sur D-CARE,
            ignorez ce message.
        </p>

        <hr style="border:none;border-top:1px solid #eeeeee;">

        <p style="font-size:12px;color:#777777;">
            L'équipe D-CARE
        </p>
    </div>
</body>
</html>
""".strip()
