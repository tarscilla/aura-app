import 'package:flutter/material.dart';
import '../theme/app_colors.dart';
import '../widgets/aura_background.dart';
import '../widgets/recomendacoes_card.dart';

class RecomendacoesPage extends StatelessWidget {
  const RecomendacoesPage({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: AuraBackground(
        child: SafeArea(
          child: Column(
            children: [
              Padding(
                padding: const EdgeInsets.fromLTRB(12, 16, 20, 12),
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
                        'Recomendações',
                        style: TextStyle(
                          fontSize: 22,
                          fontWeight: FontWeight.bold,
                          color: AppColors.title,
                        ),
                      ),
                    ),
                    const Icon(
                      Icons.auto_awesome,
                      color: AppColors.primaryDark,
                    ),
                  ],
                ),
              ),
              Expanded(
                child: SingleChildScrollView(
                  padding: const EdgeInsets.fromLTRB(20, 8, 20, 24),
                  child: const RecomendacoesCard(mostrarNovasRecomendacoes: true),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}