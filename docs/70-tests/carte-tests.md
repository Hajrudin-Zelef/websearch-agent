# Carte des tests

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

| Fichier | Tests | Premiere intention |
|---|---|---|
| `tests/test_activity.py` | 36 | test_db_path_comes_from_env |
| `tests/test_activity_alerts.py` | 7 | test_alerts_section_is_accepted_with_types |
| `tests/test_admin_ia.py` | 4 | test_dashboard_is_a_summary_with_links |
| `tests/test_admin_keys.py` | 5 | test_api_key_goes_to_secret_store_not_dotenv |
| `tests/test_admin_mobile_cards.py` | 7 | test_grid4_becomes_two_columns_on_phones |
| `tests/test_admin_sources.py` | 8 | test_peek_ne_consomme_pas |
| `tests/test_alerts_ui.py` | 4 | test_alerts_are_a_compact_list_without_inline_messages |
| `tests/test_apikeys.py` | 11 | La table clients ne doit plus avoir de colonne api_key en clair. |
| `tests/test_auth.py` | 5 | Cree une session et retourne un token. |
| `tests/test_auth_security.py` | 13 | Le code de login doit importer et utiliser secrets.compare_digest. |
| `tests/test_auto_fr_labels.py` | 12 | test_selection_en_sans_etiquette_sha_valide_et_limite |
| `tests/test_backup_restore.py` | 2 | test_backup_then_restore_roundtrip |
| `tests/test_budget.py` | 5 | test_free_source_is_unlimited |
| `tests/test_cache.py` | 6 | Met en cache et recupere. |
| `tests/test_chat_stream.py` | 2 | test_stream_returns_sse_frames |
| `tests/test_client_plans.py` | 8 | test_create_client_defaults_to_basic |
| `tests/test_collect_clean.py` | 4 | test_clean_markdown_retire_navigation_pubs_et_pied |
| `tests/test_collect_cli.py` | 3 | test_cli_collect_urls_transmet_les_options |
| `tests/test_collect_dedup.py` | 6 | test_content_fingerprint_ignore_titre_casse_et_espaces |
| `tests/test_collect_fetch.py` | 18 | test_wiki_api_url_extrait_langue_et_titre |
| `tests/test_collect_format.py` | 11 | test_slugify_accents_et_punctuation |
| `tests/test_collect_timer.py` | 1 | test_install_collect_timer_dry_run |
| `tests/test_collect_tmux.py` | 1 | test_install_collect_tmux_dry_run |
| `tests/test_collect_window.py` | 5 | test_bornes_hiver_paris |
| `tests/test_collector.py` | 22 | test_extract_inbox_urls_texte_et_markdown |
| `tests/test_completion_budget.py` | 4 | test_reasoning_model_gets_headroom |
| `tests/test_cookie_secure.py` | 2 | test_cookie_secure_follows_environment |
| `tests/test_corpus.py` | 80 | test_match_query_drops_stopwords |
| `tests/test_corpus_admin.py` | 19 | test_stats |
| `tests/test_corpus_dedup.py` | 10 | test_exact_duplicates_grouped |
| `tests/test_corpus_export.py` | 8 | test_plan_excludes_archives_vectors_and_tools |
| `tests/test_corpus_guard.py` | 3 | test_rebuild_refuse_quand_corpus_absent |
| `tests/test_corpus_mobile.py` | 10 | test_modal_is_a_native_dialog |
| `tests/test_corpus_overlay.py` | 5 | test_parse_chunk_reads_every_frontmatter_field |
| `tests/test_corpus_push.py` | 5 | test_isolation_corpus_repo_empeche_push_reel |
| `tests/test_corpus_render.py` | 7 | test_markdown_is_parsed_before_being_escaped |
| `tests/test_corpus_store.py` | 20 | test_rejects_escaping_paths |
| `tests/test_corpus_sync.py` | 5 | test_skips_without_git_repo |
| `tests/test_corpus_tool.py` | 6 | test_corpus_search_formate_les_hits |
| `tests/test_corpus_ui.py` | 8 | test_inline_handlers_are_defined |
| `tests/test_corpus_verify.py` | 9 | test_clean_corpus_has_no_error |
| `tests/test_corpus_warm.py` | 3 | test_warm_search_touche_recherche_fraicheur_et_sources |
| `tests/test_count_mojibake.py` | 3 | test_refuse_base_sans_backup |
| `tests/test_crosslingual.py` | 11 | test_detection_francais |
| `tests/test_csrf.py` | 16 | test_generate_csrf_token_returns_string |
| `tests/test_dashboard_ui.py` | 8 | test_mobile_kpi_grid_is_two_compact_columns |
| `tests/test_deepsearch.py` | 5 | test_deepsearch_returns_cited_answer |
| `tests/test_diagnostic.py` | 2 | test_diagnostic_requires_admin |
| `tests/test_docs.py` | 2 | Vérifie que le code de server.py gère correctement docs_url. |
| `tests/test_docs_coverage.py` | 3 | test_docs_cover_every_source |
| `tests/test_docs_guard.py` | 2 | test_every_script_is_listed_in_scripts_doc |
| `tests/test_docs_quality.py` | 2 | test_every_generated_doc_has_filled_sections |
| `tests/test_docs_users.py` | 5 | test_docs_file_serves_markdown |
| `tests/test_doctor.py` | 8 | test_env_permissions |
| `tests/test_empty_completion.py` | 4 | test_empty_then_content_retries_with_more_room |
| `tests/test_events.py` | 10 | test_webhook_enabled |
| `tests/test_feed_collector.py` | 10 | test_selection_ia_tech_par_defaut_et_filtre |
| `tests/test_feedback.py` | 9 | test_vote_is_appended_to_the_journal |
| `tests/test_feedback_api.py` | 10 | test_admin_vote_is_recorded |
| `tests/test_feedback_contract.py` | 4 | test_chat_exposes_request_id_without_changing_the_text |
| `tests/test_feedback_ui.py` | 6 | test_thumbs_are_shared_by_chat_and_deepsearch |
| `tests/test_fr_labeling.py` | 10 | test_prompt_versionne_temperature_zero_et_nettoyage |
| `tests/test_fr_labels_index.py` | 7 | test_labels_fr_chargees_depuis_muse_pilot_et_batches_avec_sha |
| `tests/test_groups.py` | 8 | test_defaut_gratuit_pour_outil_inconnu |
| `tests/test_import_livraisons.py` | 13 | test_importe_archive_dedup_collection_label_et_etat |
| `tests/test_integration.py` | 23 | test_login_without_2fa_rejected |
| `tests/test_jina_reader.py` | 5 | test_cle_absente_appel_sans_authorization |
| `tests/test_licenses.py` | 3 | test_collect_contains_core_packages |
| `tests/test_livraisons_timer.py` | 1 | test_install_livraisons_timer_dry_run |
| `tests/test_logging.py` | 8 | test_json_formatter_emits_expected_fields |
| `tests/test_logging_instrumentation.py` | 4 | test_corpus_index_event |
| `tests/test_logging_redaction.py` | 5 | test_github_token_is_redacted |
| `tests/test_memory_tokens.py` | 8 | test_count_and_fit_keep_system_and_recent |
| `tests/test_merge.py` | 7 | test_canonical_url_strips_tracking_and_fragment |
| `tests/test_metrics_ui.py` | 6 | test_live_badge_only_green_after_a_successful_fetch |
| `tests/test_migrations.py` | 4 | test_registry_lists_known_migrations |
| `tests/test_model_catalog_fallback.py` | 1 | test_missing_catalog_without_key_falls_back |
| `tests/test_models.py` | 9 | Le pool contient au moins 1 modele. |
| `tests/test_no_prints.py` | 1 | test_no_runtime_prints |
| `tests/test_no_silent_errors.py` | 1 | test_no_silent_except_handlers |
| `tests/test_oauth.py` | 37 | JWT créé puis vérifié avec succès. |
| `tests/test_observability_ui.py` | 10 | test_metrics_page_has_observability_tabs |
| `tests/test_parser.py` | 8 | Retourne [] pour texte vide. |
| `tests/test_plans_concurrency.py` | 14 | test_plans_have_expected_limits |
| `tests/test_propose_holdout_v4.py` | 7 | test_clean_excerpt_markdown_et_plafond_300 |
| `tests/test_provider_breaker.py` | 6 | test_breaker_starts_open |
| `tests/test_public_docs.py` | 5 | test_guides_index_is_public |
| `tests/test_rag_auth.py` | 1 | test_rag_routes_require_client_key |
| `tests/test_rag_contract.py` | 25 | test_rag_hit_contract_is_stable |
| `tests/test_rag_eval.py` | 5 | test_rag_golden_fichier_schema_et_groupes |
| `tests/test_rag_routes.py` | 3 | test_public_rebuild_is_not_exposed |
| `tests/test_rate_limit.py` | 6 | Premiere requete autorisee. |
| `tests/test_refusal.py` | 4 | test_short_valid_answer_is_not_a_refusal |
| `tests/test_release_hygiene.py` | 5 | test_release_archive_excludes_internal_material |
| `tests/test_router.py` | 20 | test_python |
| `tests/test_routes.py` | 9 | Endpoint /health repond 200. |
| `tests/test_run_fr_labels.py` | 6 | test_exclude_holdout_parametre_explicite |
| `tests/test_search_enrich.py` | 21 | test_mode_defaults_to_off |
| `tests/test_search_read_top.py` | 2 | test_read_top_ajoute_content |
| `tests/test_search_relevance.py` | 9 | test_relevance_terms_ignore_les_mots_generiques_actualite |
| `tests/test_secrets.py` | 10 | test_env_has_priority_over_settings |
| `tests/test_secrets_resilience.py` | 2 | test_stat_failure_keeps_cache |
| `tests/test_settings.py` | 4 | Recupere une cle existante. |
| `tests/test_settings_contract.py` | 12 | test_csrf_token_is_stable_and_reusable |
| `tests/test_settings_modal.py` | 5 | test_settings_is_a_fullscreen_dialog |
| `tests/test_settings_resilience.py` | 3 | Un fichier illisible ne remonte pas : on repart des valeurs par defaut. |
| `tests/test_soak.py` | 3 | test_percentile_is_empty_safe |
| `tests/test_source_groups.py` | 13 | test_registry_has_paid_sources |
| `tests/test_source_telemetry.py` | 5 | test_results_are_a_success |
| `tests/test_sources_adapters.py` | 4 | test_searxng_parses_and_truncates |
| `tests/test_sources_health_api.py` | 6 | test_health_endpoint_shape |
| `tests/test_sources_new.py` | 8 | test_youcom_parsing |
| `tests/test_sources_registry.py` | 7 | test_registry_tools_all_have_a_group |
| `tests/test_ssrf.py` | 44 | test_file_scheme_blocked |
| `tests/test_system_health.py` | 5 | test_snapshot_shape |
| `tests/test_systemctl.py` | 8 | service_restart doit écrire dans le fichier d'audit. |
| `tests/test_totp_persistence.py` | 3 | test_runtime_env_lives_in_data_dir |
| `tests/test_upgrade.py` | 3 | test_upgrade_drops_plaintext_and_adds_plan |
| `tests/test_version.py` | 3 | test_version_matches_the_version_file |
| `tests/test_write_lock.py` | 7 | test_verrou_libre_puis_relache |
