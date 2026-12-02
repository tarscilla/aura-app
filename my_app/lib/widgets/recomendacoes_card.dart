import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'package:url_launcher/url_launcher.dart';

import '../services/recomendacao_service.dart';
import '../services/favoritos_service.dart';
import '../theme/app_colors.dart';

class RecomendacoesCard extends StatefulWidget {
  final bool mostrarNovasRecomendacoes;

  const RecomendacoesCard({
    super.key,
    this.mostrarNovasRecomendacoes = false,
  });

  @override
  State<RecomendacoesCard> createState() => _RecomendacoesCardState();
}

class _RecomendacoesCardState extends State<RecomendacoesCard> {
  late Future<List<Map<String, dynamic>>> _catalogo;
  late Future<Map<String, dynamic>> _dados;

  final FavoritosService _favoritosService = FavoritosService();
  final Set<String> _favoritos = {};

  final PageController _pageController = PageController(
    viewportFraction: 0.82,
  );

  @override
  void initState() {
    super.initState();
    _carregar();
  }

  @override
  void dispose() {
    _pageController.dispose();
    super.dispose();
  }

  void _carregar() {
    _catalogo = _buscarCatalogo();
    _dados = RecomendacaoService().buscarDados();
  }

  Future<List<Map<String, dynamic>>> _buscarCatalogo() async {
    final resposta = await http
        .get(
          Uri.parse(
            'https://dummyjson.com/products/category/beauty?limit=10',
          ),
        )
        .timeout(const Duration(seconds: 20));

    if (resposta.statusCode != 200) {
      throw Exception('Não foi possível carregar os produtos.');
    }

    final dados = jsonDecode(resposta.body);

    if (dados is! Map<String, dynamic>) {
      throw Exception('Resposta inválida do catálogo.');
    }

    final produtos = List<Map<String, dynamic>>.from(
      dados['products'] ?? [],
    );

    return produtos.map((produto) {
      return {
        'id': produto['id']?.toString() ?? '',
        'nome': produto['title'] ?? 'Produto',
        'marca': produto['brand'] ?? 'Marca não informada',
        'descricao': produto['description'] ?? '',
        'preco': produto['price'],
        'imagem': produto['thumbnail'],
      };
    }).toList();
  }

  Future<void> _abrirCompra(String nome, String marca) async {
    final consulta = '$marca $nome'.trim();

    final uri = Uri.https(
      'www.google.com',
      '/search',
      {
        'tbm': 'shop',
        'q': consulta,
      },
    );

    try {
      final abriu = await launchUrl(
        uri,
        mode: LaunchMode.externalApplication,
      );

      if (!abriu && mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(
            content: Text('Não foi possível abrir a busca de ofertas.'),
          ),
        );
      }
    } catch (_) {
      if (!mounted) return;

      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Ocorreu um erro ao abrir a busca de ofertas.'),
        ),
      );
    }
  }

  String _preco(dynamic valor) {
    if (valor == null || valor is! num) return '';

    return 'R\$ ${valor.toStringAsFixed(2).replaceAll('.', ',')}';
  }

  Widget _titulo(String texto) {
    return Padding(
      padding: const EdgeInsets.only(
        bottom: 12,
        top: 8,
      ),
      child: Text(
        texto,
        style: const TextStyle(
          color: AppColors.title,
          fontSize: 15,
          fontWeight: FontWeight.w700,
        ),
      ),
    );
  }

  Widget _imagem(
    String? url, {
    double width = 110,
    double height = 110,
  }) {
    final imagemDisponivel = url != null && url.trim().isNotEmpty;

    return Container(
      width: width,
      height: height,
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(12),
      ),
      clipBehavior: Clip.antiAlias,
      child: imagemDisponivel
          ? Image.network(
              url,
              fit: BoxFit.contain,
              errorBuilder: (_, __, ___) {
                return const Icon(
                  Icons.spa_outlined,
                  color: AppColors.primaryDark,
                  size: 34,
                );
              },
              loadingBuilder: (context, child, progress) {
                if (progress == null) return child;

                return const Center(
                  child: SizedBox(
                    width: 22,
                    height: 22,
                    child: CircularProgressIndicator(
                      strokeWidth: 2,
                    ),
                  ),
                );
              },
            )
          : const Icon(
              Icons.spa_outlined,
              color: AppColors.primaryDark,
              size: 34,
            ),
    );
  }

  Future<void> _favoritar(
    Map<String, dynamic> produto,
    String chave,
  ) async {
    if (_favoritos.contains(chave)) return;

    try {
      await _favoritosService.adicionar(produto);

      if (!mounted) return;

      setState(() {
        _favoritos.add(chave);

        // favoritou um produto da mineração: recarrega as recomendações
        if (chave.startsWith('apriori-')) {
          _dados = RecomendacaoService().buscarDados();
        }
      });

      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Adicionado aos favoritos!'),
        ),
      );
    } catch (_) {
      if (!mounted) return;

      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Não foi possível salvar o favorito.'),
        ),
      );
    }
  }

  Widget _cardCarrossel(Map<String, dynamic> produto) {
    final nome = produto['nome']?.toString() ?? 'Produto';
    final marca = produto['marca']?.toString() ?? '';
    final descricao = produto['descricao']?.toString() ?? '';
    final imagem = produto['imagem']?.toString();
    final preco = produto['preco'];
    final id = produto['id']?.toString() ?? nome;
    final chave = 'catalogo-$id';

    return Container(
      margin: const EdgeInsets.only(
        right: 12,
        bottom: 5,
      ),
      padding: const EdgeInsets.all(13),
      decoration: BoxDecoration(
        color: AppColors.field,
        borderRadius: BorderRadius.circular(16),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Center(
            child: _imagem(
              imagem,
              width: 100,
              height: 100,
            ),
          ),
          const SizedBox(height: 8),
          Text(
            marca,
            maxLines: 1,
            overflow: TextOverflow.ellipsis,
            style: const TextStyle(
              color: AppColors.primaryDark,
              fontSize: 11,
              fontWeight: FontWeight.w700,
            ),
          ),
          const SizedBox(height: 3),
          Text(
            nome,
            maxLines: 2,
            overflow: TextOverflow.ellipsis,
            style: const TextStyle(
              color: AppColors.title,
              fontSize: 13,
              fontWeight: FontWeight.w700,
            ),
          ),
          const SizedBox(height: 4),
          Text(
            descricao,
            maxLines: 2,
            overflow: TextOverflow.ellipsis,
            style: const TextStyle(
              color: AppColors.subtitle,
              fontSize: 10,
            ),
          ),
          const Spacer(),
          if (preco != null)
            Text(
              _preco(preco),
              style: const TextStyle(
                color: AppColors.primaryDark,
                fontWeight: FontWeight.w700,
                fontSize: 13,
              ),
            ),
          const SizedBox(height: 4),
          Row(
            children: [
              Expanded(
                child: TextButton(
                  onPressed: () => _abrirCompra(nome, marca),
                  style: TextButton.styleFrom(
                    backgroundColor: AppColors.primaryDark,
                    foregroundColor: Colors.white,
                    padding: const EdgeInsets.symmetric(vertical: 7),
                    tapTargetSize: MaterialTapTargetSize.shrinkWrap,
                  ),
                  child: const Text(
                    'Pesquisar ofertas',
                    style: TextStyle(fontSize: 11),
                  ),
                ),
              ),
              IconButton(
                tooltip: 'Adicionar aos favoritos',
                visualDensity: VisualDensity.compact,
                onPressed: _favoritos.contains(chave)
                    ? null
                    : () => _favoritar(
                          {
                            ...produto,
                            'id': id,
                            'preco_brl': preco,
                          },
                          chave,
                        ),
                icon: Icon(
                  _favoritos.contains(chave)
                      ? Icons.favorite
                      : Icons.favorite_border,
                  color: _favoritos.contains(chave)
                      ? const Color(0xFFAD1457)
                      : AppColors.primaryDark,
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }

  Widget _carrossel() {
    return FutureBuilder<List<Map<String, dynamic>>>(
      future: _catalogo,
      builder: (context, snapshot) {
        if (snapshot.connectionState == ConnectionState.waiting) {
          return const Center(
            child: Padding(
              padding: EdgeInsets.all(18),
              child: CircularProgressIndicator(),
            ),
          );
        }

        if (snapshot.hasError || !snapshot.hasData) {
          return Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Text(
                'Não foi possível carregar os produtos.',
                style: TextStyle(
                  color: AppColors.subtitle,
                  fontSize: 12,
                ),
              ),
              TextButton(
                onPressed: () {
                  setState(() {
                    _catalogo = _buscarCatalogo();
                  });
                },
                child: const Text('Tentar novamente'),
              ),
            ],
          );
        }

        final produtos = snapshot.data!;

        if (produtos.isEmpty) {
          return const Text(
            'Nenhum produto encontrado no catálogo.',
            style: TextStyle(
              color: AppColors.subtitle,
              fontSize: 12,
            ),
          );
        }

        return Column(
          children: [
            SizedBox(
              height: 295,
              child: PageView.builder(
                controller: _pageController,
                itemCount: produtos.length,
                itemBuilder: (context, index) {
                  return _cardCarrossel(produtos[index]);
                },
              ),
            ),
            const SizedBox(height: 5),
            const Text(
              'Deslize para o lado para ver mais produtos',
              style: TextStyle(
                color: AppColors.subtitle,
                fontSize: 10,
              ),
            ),
          ],
        );
      },
    );
  }

  Widget _produtoPersonalizado(Map<String, dynamic> produto) {
    final nome = produto['nome']?.toString() ?? 'Produto';
    final marca = produto['marca']?.toString() ?? '';
    final imagem = produto['imagem']?.toString();
    final descricao = produto['descricao']?.toString() ?? '';
    final motivo = produto['motivo']?.toString() ?? '';
    final id = produto['id']?.toString() ?? nome;
    final chave = 'perfil-$id';

    return Container(
      margin: const EdgeInsets.only(bottom: 12),
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: AppColors.field,
        borderRadius: BorderRadius.circular(14),
      ),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          _imagem(
            imagem,
            width: 85,
            height: 100,
          ),
          const SizedBox(width: 11),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  marca,
                  style: const TextStyle(
                    color: AppColors.primaryDark,
                    fontSize: 11,
                    fontWeight: FontWeight.w700,
                  ),
                ),
                const SizedBox(height: 4),
                Text(
                  nome,
                  style: const TextStyle(
                    color: AppColors.title,
                    fontSize: 13,
                    fontWeight: FontWeight.w700,
                  ),
                ),
                if (descricao.isNotEmpty) ...[
                  const SizedBox(height: 5),
                  Text(
                    descricao,
                    style: const TextStyle(
                      color: AppColors.subtitle,
                      fontSize: 10,
                    ),
                  ),
                ],
                if (motivo.isNotEmpty) ...[
                  const SizedBox(height: 5),
                  Text(
                    motivo,
                    style: const TextStyle(
                      color: AppColors.subtitle,
                      fontSize: 10,
                    ),
                  ),
                ],
                const SizedBox(height: 8),
                Row(
                  children: [
                    Expanded(
                      child: TextButton(
                        onPressed: () => _abrirCompra(nome, marca),
                        style: TextButton.styleFrom(
                          backgroundColor: AppColors.primaryDark,
                          foregroundColor: Colors.white,
                          padding: const EdgeInsets.symmetric(
                            horizontal: 8,
                            vertical: 7,
                          ),
                          minimumSize: const Size(0, 32),
                          tapTargetSize: MaterialTapTargetSize.shrinkWrap,
                        ),
                        child: const Text(
                          'Comparar preços',
                          style: TextStyle(fontSize: 10),
                        ),
                      ),
                    ),
                    IconButton(
                      tooltip: 'Adicionar aos favoritos',
                      visualDensity: VisualDensity.compact,
                      onPressed: _favoritos.contains(chave)
                          ? null
                          : () => _favoritar(
                                {
                                  ...produto,
                                  'id': id,
                                  'preco_brl': produto['preco_brl'],
                                },
                                chave,
                              ),
                      icon: Icon(
                        _favoritos.contains(chave)
                            ? Icons.favorite
                            : Icons.favorite_border,
                        color: _favoritos.contains(chave)
                            ? const Color(0xFFAD1457)
                            : AppColors.primaryDark,
                        size: 21,
                      ),
                    ),
                  ],
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _produtoApriori(Map<String, dynamic> produto) {
    final confianca = produto['confidence'] is num
        ? (produto['confidence'] as num) * 100
        : 0.0;

    final lift = produto['lift'] is num
        ? (produto['lift'] as num).toStringAsFixed(2)
        : '0';

    final nome = produto['nome']?.toString();
    final id = produto['id']?.toString() ??
        produto['product_id']?.toString() ??
        '';

    final nomeExibido = nome != null && nome.trim().isNotEmpty
        ? nome
        : 'Produto $id';

    final descricao = produto['descricao']?.toString() ?? '';
    final chave = 'apriori-$id';

    return Container(
      width: double.infinity,
      margin: const EdgeInsets.only(bottom: 10),
      padding: const EdgeInsets.all(13),
      decoration: BoxDecoration(
        color: AppColors.field,
        borderRadius: BorderRadius.circular(13),
      ),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          _imagem(
            produto['imagem']?.toString(),
            width: 70,
            height: 70,
          ),
          const SizedBox(width: 11),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  produto['brand']?.toString() ??
                      produto['marca']?.toString() ??
                      'Marca não informada',
                  style: const TextStyle(
                    color: AppColors.primaryDark,
                    fontWeight: FontWeight.w700,
                    fontSize: 12,
                  ),
                ),
                const SizedBox(height: 4),
                Text(
                  nomeExibido,
                  style: const TextStyle(
                    color: AppColors.title,
                    fontSize: 13,
                    fontWeight: FontWeight.w600,
                  ),
                ),
                if (descricao.isNotEmpty) ...[
                  const SizedBox(height: 4),
                  Text(
                    descricao,
                    maxLines: 3,
                    overflow: TextOverflow.ellipsis,
                    style: const TextStyle(
                      color: AppColors.subtitle,
                      fontSize: 10,
                    ),
                  ),
                ],
                const SizedBox(height: 7),
                Wrap(
                  spacing: 12,
                  runSpacing: 5,
                  children: [
                    Text(
                      'Avaliações positivas: ${produto['purchases'] ?? 0}',
                      style: const TextStyle(
                        color: AppColors.subtitle,
                        fontSize: 10,
                      ),
                    ),
                    Text(
                      'Confiança: ${confianca.toStringAsFixed(1)}%',
                      style: const TextStyle(
                        color: AppColors.subtitle,
                        fontSize: 10,
                      ),
                    ),
                    Text(
                      'Lift: $lift',
                      style: const TextStyle(
                        color: AppColors.subtitle,
                        fontSize: 10,
                      ),
                    ),
                  ],
                ),
              ],
            ),
          ),
          IconButton(
            tooltip: 'Adicionar aos favoritos',
            visualDensity: VisualDensity.compact,
            onPressed: _favoritos.contains(chave)
                ? null
                : () => _favoritar(
                      {
                        'id': id,
                        'nome': nomeExibido,
                        'marca': produto['brand']?.toString() ??
                            produto['marca']?.toString() ??
                            '',
                        'descricao': descricao,
                        'imagem': produto['imagem'],
                        'preco_brl': null,
                      },
                      chave,
                    ),
            icon: Icon(
              _favoritos.contains(chave)
                  ? Icons.favorite
                  : Icons.favorite_border,
              color: _favoritos.contains(chave)
                  ? const Color(0xFFAD1457)
                  : AppColors.primaryDark,
            ),
          ),
        ],
      ),
    );
  }

  Widget _recomendacoesPersonalizadas() {
    return FutureBuilder<Map<String, dynamic>>(
      future: _dados,
      builder: (context, snapshot) {
        if (snapshot.connectionState == ConnectionState.waiting) {
          return const Center(
            child: Padding(
              padding: EdgeInsets.all(18),
              child: CircularProgressIndicator(),
            ),
          );
        }

        if (snapshot.hasError) {
          return Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Text(
                'Não foi possível carregar as recomendações.',
                style: TextStyle(
                  color: AppColors.subtitle,
                  fontSize: 12,
                ),
              ),
              TextButton(
                onPressed: () {
                  setState(() {
                    _dados = RecomendacaoService().buscarDados();
                  });
                },
                child: const Text('Tentar novamente'),
              ),
            ],
          );
        }

        final personalizadas = List<Map<String, dynamic>>.from(
          snapshot.data?['personalizacao_perfil'] ?? [],
        );

        final apriori = List<Map<String, dynamic>>.from(
          snapshot.data?['mineracao_dados'] ?? [],
        );

        return Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            _titulo('Produtos indicados para seu perfil'),
            if (personalizadas.isEmpty)
              const Text(
                'Não encontramos produtos para os dados informados.',
                style: TextStyle(
                  color: AppColors.subtitle,
                  fontSize: 12,
                ),
              ),
            for (final produto in personalizadas)
              _produtoPersonalizado(produto),
            const SizedBox(height: 12),
            const Divider(color: AppColors.fieldBorder),
            _titulo('Recomendações inteligentes — Apriori'),
            const Text(
              'Produtos que as mesmas usuárias costumam avaliar bem juntos, identificados na base de dados.',
              style: TextStyle(
                color: AppColors.subtitle,
                fontSize: 11,
              ),
            ),
            const SizedBox(height: 10),
            if (apriori.isEmpty)
              const Text(
                'Nenhuma associação encontrada na base de avaliações.',
                style: TextStyle(
                  color: AppColors.subtitle,
                  fontSize: 12,
                ),
              ),
            for (final produto in apriori) _produtoApriori(produto),
          ],
        );
      },
    );
  }

  @override
  Widget build(BuildContext context) {
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(17),
      decoration: BoxDecoration(
        color: const Color(0xF2FFFFFF),
        borderRadius: BorderRadius.circular(22),
        border: Border.all(
          color: AppColors.fieldBorder,
        ),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Row(
            children: [
              Icon(
                Icons.auto_awesome,
                color: AppColors.primaryDark,
              ),
              SizedBox(width: 8),
              Text(
                'Explore produtos de beleza',
                style: TextStyle(
                  color: AppColors.title,
                  fontSize: 17,
                  fontWeight: FontWeight.w700,
                ),
              ),
            ],
          ),
          const SizedBox(height: 12),
          _carrossel(),
          if (widget.mostrarNovasRecomendacoes) ...[
            const SizedBox(height: 20),
            const Divider(color: AppColors.fieldBorder),
            _recomendacoesPersonalizadas(),
          ],
        ],
      ),
    );
  }
}