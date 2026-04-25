import json
from django.contrib.auth import authenticate, get_user_model
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from rest_framework_simplejwt.tokens import RefreshToken
from user.models import TwoFactorCode
from user.utils import generate_random_code, send_message_by_evolution_api

User = get_user_model()


def _parse_body(request):
    try:
        body = json.loads(request.body or "{}")
        if not isinstance(body, dict):
            return None
        return body
    except json.JSONDecodeError:
        return None


@csrf_exempt
def register_view(request):
    if request.method != "POST":
        return JsonResponse({"detail": "Metodo nao permitido."}, status=405)

    data = _parse_body(request)
    if data is None:
        return JsonResponse({"detail": "JSON invalido."}, status=400)

    name = data.get("name")
    email = data.get("email")
    password = data.get("password")
    phone = data.get("phone")

    if not name or not email or not password or not phone:
        return JsonResponse(
            {"detail": "Campos obrigatorios: name, email, phone, password."},
            status=400,
        )

    if User.objects.filter(email=email).exists():
        return JsonResponse({"detail": "Email ja cadastrado."}, status=400)

    if User.objects.filter(phone=phone).exists():
        return JsonResponse({"detail": "Celular ja cadastrado."}, status=400)

    user = User.objects.create_user(
        email=email, password=password, name=name, phone=phone
    )

    return JsonResponse(
        {
            "detail": "Usuario registrado com sucesso.",
            "user": {
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "phone": user.phone,
            },
        },
        status=201,
    )


@csrf_exempt
def login_view(request):
    if request.method != "POST":
        return JsonResponse({"detail": "Metodo nao permitido."}, status=405)

    data = _parse_body(request)
    if data is None:
        return JsonResponse({"detail": "JSON invalido."}, status=400)

    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return JsonResponse(
            {"detail": "Campos obrigatorios: email, password."},
            status=400,
        )

    user = authenticate(request, email=email, password=password)
    if user is None:
        return JsonResponse({"detail": "Credenciais invalidas."}, status=401)

    code = generate_random_code()

    TwoFactorCode.objects.create(user=user, code=code)
    text = f"""
    Seu código de acesso é: *{code}*
    """
    send_message = send_message_by_evolution_api(text, user.phone)
    if send_message:
        return JsonResponse({"2fa_required": True})
    return JsonResponse({"detail": "Ocorreu um erro ao enviar o código de acesso!"})


@csrf_exempt
def verify_view(request):
    data = _parse_body(request)

    if data is None:
        return JsonResponse({"detail": "JSON invalido."}, status=400)

    email = data.get("email")
    code = data.get("code")

    if not email or not code:
        return JsonResponse(
            {"detail": "Campos obrigatorios: email, password."},
            status=400,
        )

    two_factor = TwoFactorCode.objects.filter(user__email=email, code=code).last()

    if not two_factor:
        return JsonResponse({"detail": "Código expirado ou invalido"}, status=400)

    if two_factor.is_expired():
        return JsonResponse({"detail": "Código expirado ou invalido"}, status=400)

    refresh = RefreshToken.for_user(two_factor.user)
    return JsonResponse(
        {
            "detail": "Login realizado com sucesso.",
            "tokens": {
                "access": str(refresh.access_token),
                "refresh": str(refresh),
            },
            "user": {
                "id": two_factor.user.id,
                "name": two_factor.user.name,
                "email": two_factor.user.email,
            },
        },
        status=200,
    )
