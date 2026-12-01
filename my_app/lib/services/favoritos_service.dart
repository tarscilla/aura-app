import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:firebase_auth/firebase_auth.dart';

class FavoritosService {
  final FirebaseFirestore _firestore = FirebaseFirestore.instance;
  final FirebaseAuth _auth = FirebaseAuth.instance;

  CollectionReference<Map<String, dynamic>> _colecao() {
    final usuario = _auth.currentUser;

    if (usuario == null) {
      throw Exception('Faça login para utilizar os favoritos.');
    }

    return _firestore
        .collection('usuarios')
        .doc(usuario.uid)
        .collection('favoritos');
  }

  Future<void> adicionar(Map<String, dynamic> produto) async {
    final id = produto['id']?.toString();

    if (id == null || id.isEmpty) {
      throw Exception('Não foi possível identificar este produto.');
    }

    await _colecao().doc(id).set({
      ...produto,
      'id': id,
      'salvoEm': FieldValue.serverTimestamp(),
    });
  }

  Future<void> remover(String id) async {
    await _colecao().doc(id).delete();
  }

  Future<bool> verificar(String id) async {
    final documento = await _colecao().doc(id).get();
    return documento.exists;
  }

  Stream<QuerySnapshot<Map<String, dynamic>>> listar() {
    return _colecao().snapshots();
  }
}