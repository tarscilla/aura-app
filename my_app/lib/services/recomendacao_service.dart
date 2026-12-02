import 'package:flutter/foundation.dart' show kIsWeb;
import 'dart:convert';
import 'package:http/http.dart' as http;
import 'package:firebase_auth/firebase_auth.dart';
import 'package:cloud_firestore/cloud_firestore.dart';

class RecomendacaoService {
    static const String _url = kIsWeb
      ? 'http://localhost:8000/recomendacoes'
      : 'http://10.0.2.2:8000/recomendacoes';

  Future<Map<String, dynamic>> buscarDados() async {
    final usuario = FirebaseAuth.instance.currentUser;

    String tipoPele = '';
    String tipoCabelo = '';

    if (usuario != null) {
      final documento = await FirebaseFirestore.instance
          .collection('usuarios')
          .doc(usuario.uid)
          .get();

      final dados = documento.data() ?? {};

      tipoPele = (dados['tipoPele'] ?? '').toString();
      tipoCabelo = (dados['tipoCabelo'] ?? '').toString();
    }

    final resposta = await http
        .post(
          Uri.parse(_url),
          headers: {
            'Content-Type': 'application/json',
          },
          body: jsonEncode({
            'tipo_pele': tipoPele,
            'tipo_cabelo': tipoCabelo,
            'produtos_comprados': ['5759491'],
          }),
        )
        .timeout(const Duration(seconds: 20));

    if (resposta.statusCode != 200) {
      throw Exception(
        'Erro ao consultar recomendações: ${resposta.statusCode}',
      );
    }

    final dados = jsonDecode(resposta.body);

    if (dados is! Map<String, dynamic>) {
      throw Exception('Resposta inválida da API.');
    }

    return {
      'personalizacao_perfil':
          List<Map<String, dynamic>>.from(
        dados['personalizacao_perfil'] ?? [],
      ),
      'mineracao_dados':
          List<Map<String, dynamic>>.from(
        dados['mineracao_dados'] ?? [],
      ),
    };
  }
}