import 'package:flutter/material.dart';
import '../services/favoritos_service.dart';
import '../theme/app_colors.dart';

class FavoritosPage extends StatelessWidget {
  const FavoritosPage({super.key});

  String _formatarPreco(dynamic valor) {
    if (valor == null) return 'Preço indisponível';

    return 'R\$ ${(valor as num).toStringAsFixed(2).replaceAll('.', ',')}';
  }

  @override
  Widget build(BuildContext context) {
    final favoritosService = FavoritosService();

    return Scaffold(
      body: Container(
        decoration: const BoxDecoration(
          gradient: LinearGradient(
            colors: [
              Color(0xFFFFF5F7),
              Color(0xFFFCE8EF),
              Color(0xFFFFF9FA),
            ],
            begin: Alignment.topCenter,
            end: Alignment.bottomCenter,
          ),
        ),
        child: SafeArea(
          child: Column(
            children: [
              Padding(
                padding: const EdgeInsets.fromLTRB(16, 18, 24, 16),
                child: Row(
                  children: [
                    IconButton(
                      onPressed: () => Navigator.pop(context),
                      icon: const Icon(
                        Icons.arrow_back_ios_new,
                        color: AppColors.title,
                      ),
                    ),
                    const Expanded(
                      child: Text(
                        'Meus favoritos',
                        style: TextStyle(
                          fontSize: 22,
                          fontWeight: FontWeight.bold,
                          color: AppColors.title,
                        ),
                      ),
                    ),
                    const Icon(
                      Icons.favorite,
                      color: AppColors.primaryDark,
                    ),
                  ],
                ),
              ),
              Expanded(
                child: StreamBuilder(
                  stream: favoritosService.listar(),
                  builder: (context, snapshot) {
                    if (snapshot.connectionState == ConnectionState.waiting) {
                      return const Center(
                        child: CircularProgressIndicator(),
                      );
                    }

                    if (snapshot.hasError) {
                      return const Center(
                        child: Padding(
                          padding: EdgeInsets.all(24),
                          child: Text(
                            'Não foi possível carregar seus favoritos. Verifique sua conexão e tente novamente.',
                            textAlign: TextAlign.center,
                            style: TextStyle(color: AppColors.subtitle),
                          ),
                        ),
                      );
                    }

                    final documentos = snapshot.data?.docs ?? [];

                    if (documentos.isEmpty) {
                      return const Center(
                        child: Padding(
                          padding: EdgeInsets.all(32),
                          child: Column(
                            mainAxisSize: MainAxisSize.min,
                            children: [
                              Icon(
                                Icons.favorite_border,
                                size: 64,
                                color: AppColors.primaryDark,
                              ),
                              SizedBox(height: 16),
                              Text(
                                'Sua lista está vazia',
                                style: TextStyle(
                                  fontSize: 18,
                                  fontWeight: FontWeight.bold,
                                  color: AppColors.title,
                                ),
                              ),
                              SizedBox(height: 8),
                              Text(
                                'Toque no coração dos produtos que deseja guardar.',
                                textAlign: TextAlign.center,
                                style: TextStyle(
                                  color: AppColors.subtitle,
                                ),
                              ),
                            ],
                          ),
                        ),
                      );
                    }

                    return ListView.builder(
                      padding: const EdgeInsets.symmetric(horizontal: 20),
                      itemCount: documentos.length,
                      itemBuilder: (context, index) {
                        final documento = documentos[index];
                        final produto = documento.data();

                        return Container(
                          margin: const EdgeInsets.only(bottom: 12),
                          padding: const EdgeInsets.all(12),
                          decoration: BoxDecoration(
                            color: Colors.white,
                            borderRadius: BorderRadius.circular(16),
                          ),
                          child: Row(
                            children: [
                              ClipRRect(
                                borderRadius: BorderRadius.circular(10),
                                child: Image.network(
                                  produto['imagem']?.toString() ?? '',
                                  width: 76,
                                  height: 82,
                                  fit: BoxFit.cover,
                                  errorBuilder: (context, error, stackTrace) {
                                    return const SizedBox(
                                      width: 76,
                                      height: 82,
                                      child: Icon(
                                        Icons.image_not_supported,
                                      ),
                                    );
                                  },
                                ),
                              ),
                              const SizedBox(width: 12),
                              Expanded(
                                child: Column(
                                  crossAxisAlignment: CrossAxisAlignment.start,
                                  children: [
                                    Text(
                                      (produto['marca'] ?? '').toString(),
                                      style: const TextStyle(
                                        color: AppColors.primaryDark,
                                        fontSize: 12,
                                        fontWeight: FontWeight.bold,
                                      ),
                                    ),
                                    const SizedBox(height: 4),
                                    Text(
                                      (produto['nome'] ?? 'Produto').toString(),
                                      style: const TextStyle(
                                        color: AppColors.title,
                                        fontWeight: FontWeight.w600,
                                      ),
                                    ),
                                    const SizedBox(height: 6),
                                    Text(
                                      _formatarPreco(produto['preco_brl']),
                                      style: const TextStyle(
                                        color: AppColors.title,
                                        fontWeight: FontWeight.bold,
                                      ),
                                    ),
                                  ],
                                ),
                              ),
                              IconButton(
                                onPressed: () async {
                                  try {
                                    await favoritosService.remover(
                                      documento.id,
                                    );
                                  } catch (e) {
                                    if (!context.mounted) return;

                                    ScaffoldMessenger.of(context).showSnackBar(
                                      SnackBar(
                                        content: Text(
                                          'Não foi possível remover: $e',
                                        ),
                                      ),
                                    );
                                  }
                                },
                                icon: const Icon(
                                  Icons.favorite,
                                  color: AppColors.primaryDark,
                                ),
                              ),
                            ],
                          ),
                        );
                      },
                    );
                  },
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}