# Requirements to tests

97 test methods, run with `python3 -B -W always::ResourceWarning -m unittest discover -s tests`. A test compares this list with the test files, so a renamed or missing test fails the suite.

| Requirement | Tests |
|---|---|
| Frozen acceptance cases | `test_the_oracle_is_the_frozen_file`, `test_every_case_matches_exit_stdout_and_stderr`, `test_a_wrong_exit_output_or_error_text_is_rejected` |
| Input size and arguments | `test_16384_bytes_are_accepted_and_16385_are_not`, `test_overflow_is_refused_while_the_sender_keeps_the_stream_open`, `test_no_read_asks_past_byte_16385`, `test_a_late_byte_after_a_full_document_is_still_refused`, `test_arguments_are_refused_before_standard_input_is_read`, `test_arguments_are_refused_while_the_input_pipe_stays_open` |
| Strict JSON | `test_malformed_documents`, `test_numbers_must_be_plain_integers`, `test_non_ascii_text_is_refused_outside_strings_before_decoding`, `test_a_long_number_is_refused_whatever_the_interpreter_digit_limit`, `test_duplicate_keys_at_every_level`, `test_an_escaped_key_duplicates_its_plain_form_at_every_level`, `test_an_escaped_spelling_of_a_value_is_the_same_value`, `test_minus_zero_is_the_integer_zero`, `test_utf8_split_between_two_reads_is_judged_as_one_text`, `test_nesting_is_bounded_at_six_containers`, `test_input_never_reaches_the_output` |
| Stream failures and Ctrl-C | `test_short_reads_are_joined`, `test_a_failed_read_is_an_io_error`, `test_a_write_only_standard_input_is_an_io_error`, `test_closed_descriptors`, `test_a_closed_reader_exits_3_without_a_traceback`, `test_a_full_device_exits_3`, `test_short_writes_continue_and_a_stalled_write_fails`, `test_a_failure_after_partial_output_adds_nothing`, `test_non_blocking_streams_wait`, `test_interrupt_during_a_read_exits_130_with_no_output`, `test_ctrl_c_while_modules_load_exits_130`, `test_ctrl_c_during_the_write_exits_130` |
| No side effects | `test_a_run_opens_no_file_starts_nothing_and_leaves_nothing`, `test_the_audit_hook_reports_planted_effects`, `test_the_source_imports_only_five_modules_and_reads_no_clock_or_environment` |
| Complete input | `test_every_word_is_accepted_and_its_aliases_are_not`, `test_integers_at_and_past_their_bounds`, `test_tool_ids`, `test_permission_arrays`, `test_every_record_field_at_and_past_its_bounds`, `test_an_error_in_an_old_revision_still_rejects_the_document`, `test_64_records_are_counted_before_duplicates_are_removed`, `test_containers_and_partial_arrays`, `test_missing_extra_and_misspelled_fields_at_every_level` |
| Scope rules | `test_all_1536_proposals`, `test_a_blocked_proposal_still_lists_every_control_it_lacks` |
| Evidence ledger | `test_224_cases_of_one_control_among_seven`, `test_order_and_duplicates_change_nothing_and_the_input_is_unchanged`, `test_records_for_controls_that_do_not_apply_are_ignored`, `test_an_earlier_revision_is_never_proof_and_never_denial`, `test_the_latest_day_wins_whatever_it_holds`, `test_time_alone_can_turn_a_pass_stale_and_clears_nothing` |
| Decisions | `test_3000_random_proposals_match_the_second_implementation`, `test_rejection_outranks_gaps_and_every_reason_survives`, `test_a_denial_and_a_gap_together_are_a_rejection`, `test_removing_or_aging_evidence_never_creates_eligibility`, `test_each_scope_change_needs_new_proof`, `test_a_later_reassessment_supersedes_a_denial`, `test_omitted_and_mislabeled_facts_cannot_be_detected`, `test_only_pilot_review_exits_0` |
| Report form and fixed order | `test_the_report_has_exactly_the_specified_fields_and_row_shape`, `test_unchanged_facts_give_identical_bytes_whatever_their_order`, `test_output_is_one_sorted_compact_ascii_line` |
| Demonstrations | `test_two_runs_equal_each_other_and_the_committed_files`, `test_the_scenarios_cover_every_decision_state_and_blocker`, `test_the_summary_shows_decision_blockers_and_ledger`, `test_a_wrong_answer_fails_and_exits_1`, `test_a_scenario_file_of_the_wrong_shape_exits_2`, `test_an_answer_of_any_shape_can_be_summarized`, `test_a_timeout_or_a_process_that_cannot_start_is_a_failed_scenario` |
| Demonstration output | `test_an_existing_path_is_refused_and_unchanged`, `test_a_directory_that_appears_during_the_run_is_not_touched`, `test_parent_components_and_links_are_refused`, `test_competing_runs_leave_one_complete_result`, `test_a_file_that_appears_in_the_new_directory_is_kept`, `test_a_partly_written_file_is_removed`, `test_ctrl_c_while_creating_the_directory_or_a_file_leaves_nothing_behind`, `test_a_second_ctrl_c_during_cleanup_leaves_nothing_behind`, `test_an_ignored_ctrl_c_stays_ignored`, `test_cleanup_keeps_a_file_that_replaced_its_own`, `test_a_path_that_cannot_be_checked_is_an_output_error`, `test_a_failure_or_interrupt_removes_only_owned_files`, `test_cleanup_keeps_a_file_it_did_not_create`, `test_exit_codes_for_usage_bad_scenarios_write_failure_and_interrupt`, `test_a_full_device_exits_2_and_creates_no_directory`, `test_a_missing_standard_output_exits_2` |
| Documents and workflow | `test_the_readme_diagram_is_the_component_file`, `test_the_quick_start_output_and_the_exit_codes_named_beside_it`, `test_the_worked_comparison_matches_the_two_bids`, `test_the_readme_tables_state_the_policy`, `test_the_new_revision_example_is_held_despite_a_good_earlier_revision`, `test_the_version_is_the_same_everywhere`, `test_the_documented_controls_and_limits_match_the_code`, `test_relative_links_and_the_requirements_map_resolve`, `test_the_license_and_scanners_have_their_original_bytes`, `test_the_scanner_scripts_are_tracked_as_executable`, `test_the_workflow_is_read_only_and_pinned` |

## Platform skips

Both Ubuntu jobs run every test. Windows skips four, because the feature they need is missing there:

- `test_interrupt_during_a_read_exits_130_with_no_output` sends SIGINT to a child process.
- `test_closed_descriptors` closes a descriptor between fork and exec.
- `test_a_full_device_exits_3` and `test_a_full_device_exits_2_and_creates_no_directory` write to `/dev/full`.

`test_parent_components_and_links_are_refused` skips its link checks when the account may not create symbolic links. `test_the_scanner_scripts_are_tracked_as_executable` is skipped outside a Git checkout.

## Continuous integration

The workflow runs the suite on Ubuntu with Python 3.11 and 3.13 and on Windows with Python 3.12. Other steps run the privacy and credential scans with planted controls and compare the demonstration output with the committed files. A pass on one machine is evidence for that machine only.
