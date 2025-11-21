from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status


class LiveCheckView(APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, request):
        return Response(
            {"status": "alive"},
            status=status.HTTP_200_OK
        )
    