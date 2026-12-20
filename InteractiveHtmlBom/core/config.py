"""Config object"""

import argparse
import os
import re

from ..compat import get_wx


class Config:
    FILE_NAME_FORMAT_HINT = (
        'Output file name format supports substitutions:\n'
        '\n'
        '    %f : original pcb file name without extension.\n'
        '    %p : pcb/project title from pcb metadata.\n'
        '    %c : company from pcb metadata.\n'
        '    %r : revision from pcb metadata.\n'
        '    %v : pcb variant.\n'
        '    %V : pcb variant or \'default\', if empty.\n'
        '    %d : pcb date from metadata if available, '
        'file modification date otherwise.\n'
        '    %D : bom generation date.\n'
        '    %T : bom generation time.\n'
        '\n'
        'Extension .html will be added automatically.'
    )  # type: str

    # Helper constants
    bom_view_choices = ['bom-only', 'left-right', 'top-bottom']
    layer_view_choices = ['F', 'FB', 'B']
    default_sort_order = [
        'C', 'R', 'L', 'D', 'U', 'Y', 'X', 'F', 'SW', 'A',
        '~',
        'HS', 'CNN', 'J', 'P', 'NT', 'MH',
    ]
    highlight_pin1_choices = ['none', 'all', 'selected']
    default_checkboxes = ['Sourced', 'Placed']
    html_config_fields = [
        'dark_mode', 'show_pads', 'show_fabrication', 'show_silkscreen',
        'highlight_pin1', 'redraw_on_drag', 'highlight_row_on_click',
        'board_rotation', 'checkboxes',
        'bom_view', 'layer_view', 'offset_back_rotation',
        'kicad_text_formatting', 'mark_when_checked', 'custom_metadata'
    ]
    default_show_group_fields = ["Value", "Footprint"]

    # Defaults

    # HTML section
    dark_mode = False
    show_pads = True
    show_fabrication = False
    show_silkscreen = True
    redraw_on_drag = True
    highlight_row_on_click = False
    highlight_pin1 = highlight_pin1_choices[0]
    board_rotation = 0
    offset_back_rotation = False
    checkboxes = ','.join(default_checkboxes)
    mark_when_checked = ''
    bom_view = bom_view_choices[1]
    layer_view = layer_view_choices[1]
    compression = True
    open_browser = True

    # General section
    bom_dest_dir = 'bom'  # This is relative to pcb file directory
    bom_name_format = 'ibom'
    component_sort_order = default_sort_order
    component_blacklist = []
    blacklist_virtual = True
    blacklist_empty_val = False
    include_tracks = False
    include_nets = False
    kicad_text_formatting = True
    custom_metadata = ''

    # Extra fields section
    extra_data_file = None
    netlist_initial_directory = ''  # This is relative to pcb file directory
    show_fields = default_show_group_fields
    group_fields = default_show_group_fields
    normalize_field_case = False
    board_variant_field = ''
    board_variant_whitelist = []
    board_variant_blacklist = []
    dnp_field = ''

    # this is cli only field
    kicad_variant = ''

    @staticmethod
    def _split(s):
        """Splits string by ',' and drops empty strings from resulting array"""
        return [a.replace('\\,', ',') for a in re.split(r'(?<!\\),', s) if a]

    @staticmethod
    def _join(lst):
        return ','.join([s.replace(',', '\\,') for s in lst])

    def __init__(self, version, local_dir):
        self.version = version
        self.local_config_file = os.path.join(local_dir, 'ibom.config.ini')
        self.global_config_file = os.path.join(
            os.path.dirname(__file__), '..', 'config.ini')

    def load_from_ini(self):
        """Init from config file if it exists."""
        if os.path.isfile(self.local_config_file):
            file = self.local_config_file
        elif os.path.isfile(self.global_config_file):
            file = self.global_config_file
        else:
            return

        f = get_wx().FileConfig(localFilename=file)

        f.SetPath('/html_defaults')
        self.dark_mode = f.ReadBool('dark_mode', self.dark_mode)
        self.show_pads = f.ReadBool('show_pads', self.show_pads)
        self.show_fabrication = f.ReadBool(
            'show_fabrication', self.show_fabrication)
        self.show_silkscreen = f.ReadBool(
            'show_silkscreen', self.show_silkscreen)
        self.redraw_on_drag = f.ReadBool('redraw_on_drag', self.redraw_on_drag)
        self.highlight_row_on_click = f.ReadBool(
            'highlight_row_on_click', self.highlight_row_on_click)
        self.highlight_pin1 = f.Read('highlight_pin1', self.highlight_pin1)
        self.board_rotation = f.ReadInt('board_rotation', self.board_rotation)
        self.offset_back_rotation = f.ReadBool(
            'offset_back_rotation', self.offset_back_rotation)
        self.checkboxes = f.Read('checkboxes', self.checkboxes)
        self.mark_when_checked = f.Read('mark_when_checked', self.mark_when_checked)
        self.bom_view = f.Read('bom_view', self.bom_view)
        self.layer_view = f.Read('layer_view', self.layer_view)
        self.compression = f.ReadBool('compression', self.compression)
        self.open_browser = f.ReadBool('open_browser', self.open_browser)

        f.SetPath('/general')
        self.bom_dest_dir = f.Read('bom_dest_dir', self.bom_dest_dir)
        self.bom_name_format = f.Read('bom_name_format', self.bom_name_format)
        self.component_sort_order = self._split(f.Read(
            'component_sort_order',
            ','.join(self.component_sort_order)))
        self.component_blacklist = self._split(f.Read(
            'component_blacklist',
            ','.join(self.component_blacklist)))
        self.blacklist_virtual = f.ReadBool(
            'blacklist_virtual', self.blacklist_virtual)
        self.blacklist_empty_val = f.ReadBool(
            'blacklist_empty_val', self.blacklist_empty_val)
        self.include_tracks = f.ReadBool('include_tracks', self.include_tracks)
        self.include_nets = f.ReadBool('include_nets', self.include_nets)

        f.SetPath('/fields')
        self.show_fields = self._split(f.Read(
            'show_fields', self._join(self.show_fields)))
        self.group_fields = self._split(f.Read(
            'group_fields', self._join(self.group_fields)))
        self.normalize_field_case = f.ReadBool(
            'normalize_field_case', self.normalize_field_case)
        self.board_variant_field = f.Read(
            'board_variant_field', self.board_variant_field)
        self.board_variant_whitelist = self._split(f.Read(
            'board_variant_whitelist',
            self._join(self.board_variant_whitelist)))
        self.board_variant_blacklist = self._split(f.Read(
            'board_variant_blacklist',
            self._join(self.board_variant_blacklist)))
        self.dnp_field = f.Read('dnp_field', self.dnp_field)

        # migration from previous settings
        if self.highlight_pin1 == '0':
            self.highlight_pin1 = 'none'
        if self.highlight_pin1 == '1':
            self.highlight_pin1 = 'all'

    def save(self, locally):
        file = self.local_config_file if locally else self.global_config_file
        print('Saving to', file)
        f = get_wx().FileConfig(localFilename=file)

        f.SetPath('/html_defaults')
        f.WriteBool('dark_mode', self.dark_mode)
        f.WriteBool('show_pads', self.show_pads)
        f.WriteBool('show_fabrication', self.show_fabrication)
        f.WriteBool('show_silkscreen', self.show_silkscreen)
        f.WriteBool('redraw_on_drag', self.redraw_on_drag)
        f.WriteBool('highlight_row_on_click', self.highlight_row_on_click)
        f.Write('highlight_pin1', self.highlight_pin1)
        f.WriteInt('board_rotation', self.board_rotation)
        f.WriteBool('offset_back_rotation', self.offset_back_rotation)
        f.Write('checkboxes', self.checkboxes)
        f.Write('mark_when_checked', self.mark_when_checked)
        f.Write('bom_view', self.bom_view)
        f.Write('layer_view', self.layer_view)
        f.WriteBool('compression', self.compression)
        f.WriteBool('open_browser', self.open_browser)

        f.SetPath('/general')
        bom_dest_dir = self.bom_dest_dir
        if bom_dest_dir.startswith(self.netlist_initial_directory):
            bom_dest_dir = os.path.relpath(
                bom_dest_dir, self.netlist_initial_directory)
        f.Write('bom_dest_dir', bom_dest_dir)
        f.Write('bom_name_format', self.bom_name_format)
        f.Write('component_sort_order',
                ','.join(self.component_sort_order))
        f.Write('component_blacklist',
                ','.join(self.component_blacklist))
        f.WriteBool('blacklist_virtual', self.blacklist_virtual)
        f.WriteBool('blacklist_empty_val', self.blacklist_empty_val)
        f.WriteBool('include_tracks', self.include_tracks)
        f.WriteBool('include_nets', self.include_nets)

        f.SetPath('/fields')
        f.Write('show_fields', self._join(self.show_fields))
        f.Write('group_fields', self._join(self.group_fields))
        f.WriteBool('normalize_field_case', self.normalize_field_case)
        f.Write('board_variant_field', self.board_variant_field)
        f.Write('board_variant_whitelist',
                self._join(self.board_variant_whitelist))
        f.Write('board_variant_blacklist',
                self._join(self.board_variant_blacklist))
        f.Write('dnp_field', self.dnp_field)
        f.Flush()

    def set_from_dialog(self, dlg):
        # type: (dialog.settings_dialog.SettingsDialogPanel) -> None
        # Html
        self.dark_mode = dlg.html.darkModeCheckbox.IsChecked()
        self.show_pads = dlg.html.showPadsCheckbox.IsChecked()
        self.show_fabrication = dlg.html.showFabricationCheckbox.IsChecked()
        self.show_silkscreen = dlg.html.showSilkscreenCheckbox.IsChecked()
        self.redraw_on_drag = dlg.html.continuousRedrawCheckbox.IsChecked()
        self.highlight_row_on_click = \
            dlg.html.highlightRowOnClickCheckbox.IsChecked()
        self.highlight_pin1 = self.highlight_pin1_choices[dlg.html.highlightPin1.Selection]
        self.board_rotation = dlg.html.boardRotationSlider.Value
        self.offset_back_rotation = \
            dlg.html.offsetBackRotationCheckbox.IsChecked()
        self.checkboxes = dlg.html.bomCheckboxesCtrl.Value
        # No dialog for mark_when_checked ...
        self.bom_view = self.bom_view_choices[dlg.html.bomDefaultView.Selection]
        self.layer_view = self.layer_view_choices[
            dlg.html.layerDefaultView.Selection]
        self.compression = dlg.html.compressionCheckbox.IsChecked()
        self.open_browser = dlg.html.openBrowserCheckbox.IsChecked()

        # General
        self.bom_dest_dir = dlg.general.bomDirPicker.Path
        self.bom_name_format = dlg.general.fileNameFormatTextControl.Value
        self.component_sort_order = dlg.general.componentSortOrderBox.GetItems()
        self.component_blacklist = dlg.general.blacklistBox.GetItems()
        self.blacklist_virtual = \
            dlg.general.blacklistVirtualCheckbox.IsChecked()
        self.blacklist_empty_val = \
            dlg.general.blacklistEmptyValCheckbox.IsChecked()
        self.include_tracks = dlg.general.includeTracksCheckbox.IsChecked()
        self.include_nets = dlg.general.includeNetsCheckbox.IsChecked()

        # Fields
        self.extra_data_file = dlg.fields.extraDataFilePicker.Path
        self.show_fields = dlg.fields.GetShowFields()
        self.group_fields = dlg.fields.GetGroupFields()
        self.normalize_field_case = dlg.fields.normalizeCaseCheckbox.Value
        self.board_variant_field = dlg.fields.boardVariantFieldBox.Value
        if self.board_variant_field == dlg.fields.NONE_STRING:
            self.board_variant_field = ''
        self.board_variant_whitelist = list(
            dlg.fields.boardVariantWhitelist.GetCheckedStrings())
        self.board_variant_blacklist = list(
            dlg.fields.boardVariantBlacklist.GetCheckedStrings())
        self.dnp_field = dlg.fields.dnpFieldBox.Value
        if self.dnp_field == dlg.fields.NONE_STRING:
            self.dnp_field = ''

    def transfer_to_dialog(self, dlg):
        # type: (dialog.settings_dialog.SettingsDialogPanel) -> None
        # Html
        dlg.html.darkModeCheckbox.Value = self.dark_mode
        dlg.html.showPadsCheckbox.Value = self.show_pads
        dlg.html.showFabricationCheckbox.Value = self.show_fabrication
        dlg.html.showSilkscreenCheckbox.Value = self.show_silkscreen
        dlg.html.highlightPin1.Selection = 0
        if self.highlight_pin1 in self.highlight_pin1_choices:
            dlg.html.highlightPin1.Selection = \
                self.highlight_pin1_choices.index(self.highlight_pin1)
        dlg.html.continuousRedrawCheckbox.Value = self.redraw_on_drag
        dlg.html.highlightRowOnClickCheckbox.Value = \
            self.highlight_row_on_click
        dlg.html.boardRotationSlider.Value = self.board_rotation
        dlg.html.offsetBackRotationCheckbox.Value = self.offset_back_rotation
        dlg.html.bomCheckboxesCtrl.Value = self.checkboxes
        # No dialog for mark_when_checked ...
        dlg.html.bomDefaultView.Selection = self.bom_view_choices.index(
            self.bom_view)
        dlg.html.layerDefaultView.Selection = self.layer_view_choices.index(
            self.layer_view)
        dlg.html.compressionCheckbox.Value = self.compression
        dlg.html.openBrowserCheckbox.Value = self.open_browser

        # General
        import os.path
        if os.path.isabs(self.bom_dest_dir):
            dlg.general.bomDirPicker.Path = self.bom_dest_dir
        else:
            dlg.general.bomDirPicker.Path = os.path.join(
                self.netlist_initial_directory, self.bom_dest_dir)
        dlg.general.fileNameFormatTextControl.Value = self.bom_name_format
        dlg.general.componentSortOrderBox.SetItems(self.component_sort_order)
        dlg.general.blacklistBox.SetItems(self.component_blacklist)
        dlg.general.blacklistVirtualCheckbox.Value = self.blacklist_virtual
        dlg.general.blacklistEmptyValCheckbox.Value = self.blacklist_empty_val
        dlg.general.includeTracksCheckbox.Value = self.include_tracks
        dlg.general.includeNetsCheckbox.Value = self.include_nets

        # Fields
        dlg.fields.extraDataFilePicker.SetInitialDirectory(
            self.netlist_initial_directory)

        def safe_set_checked_strings(clb, strings):
            current = list(clb.GetStrings())
            if current:
                present_strings = [s for s in strings if s in current]
                not_present_strings = [s for s in current if s not in strings]
                clb.Clear()
                clb.InsertItems(present_strings + not_present_strings, 0)
                clb.SetCheckedStrings(present_strings)

        dlg.fields.SetCheckedFields(self.show_fields, self.group_fields)
        dlg.fields.normalizeCaseCheckbox.Value = self.normalize_field_case
        dlg.fields.boardVariantFieldBox.Value = self.board_variant_field
        dlg.fields.OnBoardVariantFieldChange(None)
        safe_set_checked_strings(dlg.fields.boardVariantWhitelist,
                                 self.board_variant_whitelist)
        safe_set_checked_strings(dlg.fields.boardVariantBlacklist,
                                 self.board_variant_blacklist)
        dlg.fields.dnpFieldBox.Value = self.dnp_field

        if self.kicad_variant != '':
            dlg.fields.variantLabel.Show()
        dlg.fields.variantLabel.SetLabel(f'Current variant: {self.kicad_variant}')

        dlg.finish_init()

    @classmethod
    def add_options(cls, parser, version):
        # type: (argparse.ArgumentParser, str) -> None
        parser.add_argument('--show-dialog', action='store_true',
                            help='Shows config dialog. All flags except '
                                 '--kicad-variant will be ignored.')
        parser.add_argument('--kicad-variant', default='',
                            help='KiCad board variant, empty is default '
                                 'variant. (Only for KiCad v10+)')
        parser.add_argument('--version', action='version', version=version)
        # Html
        parser.add_argument('--dark-mode', help='Default to dark mode.',
                            action='store_true')
        parser.add_argument('--no-dark-mode', dest='dark_mode',
                            help='Do not default to dark mode.',
                            action='store_false', default=False)
        parser.add_argument('--hide-pads',
                            help='Hide footprint pads by default.',
                            action='store_true')
        parser.add_argument('--show-pads', dest='hide_pads',
                            help='Show footprint pads by default.',
                            action='store_false', default=False)
        parser.add_argument('--show-fabrication',
                            help='Show fabrication layer by default.',
                            action='store_true')
        parser.add_argument('--hide-fabrication', dest='show_fabrication',
                            help='Hide fabrication layer by default.',
                            action='store_false', default=False)
        parser.add_argument('--hide-silkscreen',
                            help='Hide silkscreen by default.',
                            action='store_true')
        parser.add_argument('--show-silkscreen', dest='hide_silkscreen',
                            help='Show silkscreen by default.',
                            action='store_false', default=False)
        parser.add_argument('--highlight-pin1',
                            default=cls.highlight_pin1_choices[0],
                            const=cls.highlight_pin1_choices[1],
                            choices=cls.highlight_pin1_choices,
                            nargs='?',
                            help='Highlight first pin.')
        parser.add_argument('--no-redraw-on-drag',
                            help='Do not redraw pcb on drag by default.',
                            action='store_true')
        parser.add_argument('--redraw-on-drag', dest='no_redraw_on_drag',
                            help='Redraw pcb on drag by default.',
                            action='store_false', default=False)
        parser.add_argument('--highlight-row-on-click',
                            help='Highlight row on click by default.',
                            action='store_true')
        parser.add_argument('--no-highlight-row-on-click',
                            dest='highlight_row_on_click',
                            help='Highlight row on hover instead of on click. '
                                 'This is the default.',
                            action='store_false', default=False)
        parser.add_argument('--board-rotation', type=int,
                            default=cls.board_rotation * 5,
                            help='Board rotation in degrees (-180 to 180). '
                                 'Will be rounded to multiple of 5.')
        parser.add_argument('--offset-back-rotation',
                            help='Offset the back of the pcb by 180 degrees',
                            action='store_true')
        parser.add_argument('--no-offset-back-rotation',
                            dest='offset_back_rotation',
                            help='Do not offset the back of the pcb by 180 degrees',
                            action='store_false', default=False)
        parser.add_argument('--checkboxes',
                            default=cls.checkboxes,
                            help='Comma separated list of checkbox columns.')
        parser.add_argument('--mark-when-checked',
                            default=cls.mark_when_checked,
                            help='Name of the checkbox column used to mark '
                                 'components when checked.')
        parser.add_argument('--bom-view', default=cls.bom_view,
                            choices=cls.bom_view_choices,
                            help='Default BOM view.')
        parser.add_argument('--layer-view', default=cls.layer_view,
                            choices=cls.layer_view_choices,
                            help='Default layer view.')
        parser.add_argument('--no-compression',
                            help='Disable compression of pcb data.',
                            action='store_true')
        parser.add_argument('--compression', dest='no_compression',
                            help='Enable compression of pcb data.',
                            action='store_false', default=False)
        parser.add_argument('--no-browser', help='Do not launch browser.',
                            action='store_true')
        parser.add_argument('--browser', dest='no_browser',
                            help='Launch browser.',
                            action='store_false', default=False)
        parser.add_argument('--use-ini', help='Use all run options from ibom ini file.',
                            action='store_true')

        # General
        parser.add_argument('--dest-dir', default=cls.bom_dest_dir,
                            help='Destination directory for bom file '
                                 'relative to pcb file directory.')
        parser.add_argument('--name-format', default=cls.bom_name_format,
                            help=cls.FILE_NAME_FORMAT_HINT.replace('%', '%%'))
        parser.add_argument('--include-tracks', action='store_true',
                            help='Include track/zone information in output. '
                                 'F.Cu and B.Cu layers only.')
        parser.add_argument('--exclude-tracks', dest='include_tracks',
                           action='store_false', default=False,
                           help='Exclude track/zone information from output.')
        parser.add_argument('--include-nets', action='store_true',
                            help='Include netlist information in output.')
        parser.add_argument('--exclude-nets', dest='include_nets',
                           action='store_false', default=False,
                           help='Exclude netlist information from output.')
        parser.add_argument('--sort-order',
                            help='Default sort order for components. '
                                 'Must contain "~" once.',
                            default=','.join(cls.component_sort_order))
        parser.add_argument('--blacklist',
                            default=','.join(cls.component_blacklist),
                            help='List of comma separated blacklisted '
                                 'components or prefixes with *. '
                                 'E.g. "X1,MH*"')
        parser.add_argument('--no-filter-excluded', dest='no_blacklist_virtual',
                            action='store_true',
                            help='Do not filter components marked '
                                 "'Exclude from BOM' in KiCad. For older "
                                 'KiCad versions and other parsers, exclusion '
                                 "is determined by the 'Virtual' attribute "
                                 'instead.')
        parser.add_argument('--filter-excluded', dest='no_blacklist_virtual',
                            action='store_false', default=False,
                            help='Filter components marked '
                                 "'Exclude from BOM' in KiCad. For older "
                                 'KiCad versions and other parsers, exclusion '
                                 "is determined by the 'Virtual' attribute "
                                 'instead.')
        parser.add_argument('--no-blacklist-virtual', action='store_true',
                            help='(Deprecated) Use --no-filter-excluded instead.')
        parser.add_argument('--blacklist-virtual', dest='no_blacklist_virtual',
                            action='store_false', default=False,
                            help='(Deprecated) Use --filter-excluded instead.')
        parser.add_argument('--blacklist-empty-val', action='store_true',
                            help='Blacklist components with empty value.')
        parser.add_argument('--no-blacklist-empty-val',
                            dest='blacklist_empty_val',
                            action='store_false', default=False,
                            help='Do not blacklist components with empty value.')

        # Fields section
        parser.add_argument('--netlist-file',
                            help='(Deprecated) Path to netlist or xml file.')
        parser.add_argument('--extra-data-file',
                            help='Path to netlist or xml file.')
        parser.add_argument('--extra-fields',
                            help='Passing --extra-fields "X,Y" is a shortcut '
                                 'for --show-fields and --group-fields '
                                 'with values "Value,Footprint,X,Y"')
        parser.add_argument('--show-fields',
                            default=cls._join(cls.show_fields),
                            help='List of fields to show in the BOM.')
        parser.add_argument('--group-fields',
                            default=cls._join(cls.group_fields),
                            help='Fields that components will be grouped by.')
        parser.add_argument('--normalize-field-case',
                            help='Normalize extra field name case. E.g. "MPN" '
                                 ', "mpn" will be considered the same field.',
                            action='store_true')
        parser.add_argument('--no-normalize-field-case',
                            dest='normalize_field_case',
                            help='Do not normalize extra field name case.',
                            action='store_false', default=False)
        parser.add_argument('--variant-field',
                            help='Name of the extra field that stores board '
                                 'variant for component.')
        parser.add_argument('--variants-whitelist', default='',
                            help='List of board variants to '
                                 'include in the BOM. Use "<empty>" to denote '
                                 'not set or empty value.')
        parser.add_argument('--variants-blacklist', default='',
                            help='List of board variants to '
                                 'exclude from the BOM. Use "<empty>" to denote '
                                 'not set or empty value.')
        parser.add_argument('--dnp-field', default=cls.dnp_field,
                            help='Name of the extra field that indicates '
                                 'do not populate status. Components with '
                                 'this field not empty will be excluded.')
        parser.add_argument('--custom-metadata', default='',
                            help='Custom metadata. Gets attached to '
                                 'the BOM and can be accessed in '
                                 'the user customization files.')

    def get_ini_defaults(self):
        # type: () -> dict | None
        """Read the ibom ini file and return its values keyed by the dest
        of the matching command line option, suitable for passing to
        ArgumentParser.set_defaults(). Installing the ini values as parser
        defaults makes options given on the command line override the ini
        while all other options fall back to the ini values.

        Returns None if no ini file exists in the usual locations.
        """
        import configparser

        if os.path.isfile(self.local_config_file):
            file = self.local_config_file
        elif os.path.isfile(self.global_config_file):
            file = self.global_config_file
        else:
            return None
        print("Loading options from %s" % file)

        # Interpolation is disabled because values like bom_name_format
        # legitimately contain '%'.
        ini = configparser.ConfigParser(interpolation=None)
        ini.read(file)

        # Each entry is (section, key, dest, kind) mapping an ini key to
        # the dest of the command line option holding the same setting.
        # kind describes how the ini value translates to the value argparse
        # would have produced for that dest:
        #   'bool': same boolean
        #   'not' : inverted boolean (the ini stores the positive setting,
        #           the option's dest stores the negated one)
        #   'str' : verbatim string; comma separated lists stay joined,
        #           set_from_args splits them
        # board_rotation is handled separately below. extra_data_file is
        # intentionally not read from the ini; it is chosen dynamically
        # unless given on the command line.
        ini_options = [
            # Html
            ('html_defaults', 'dark_mode', 'dark_mode', 'bool'),
            ('html_defaults', 'show_pads', 'hide_pads', 'not'),
            ('html_defaults', 'show_fabrication', 'show_fabrication',
             'bool'),
            ('html_defaults', 'show_silkscreen', 'hide_silkscreen', 'not'),
            ('html_defaults', 'highlight_pin1', 'highlight_pin1', 'str'),
            ('html_defaults', 'redraw_on_drag', 'no_redraw_on_drag', 'not'),
            ('html_defaults', 'highlight_row_on_click',
             'highlight_row_on_click', 'bool'),
            ('html_defaults', 'offset_back_rotation', 'offset_back_rotation',
             'bool'),
            ('html_defaults', 'checkboxes', 'checkboxes', 'str'),
            ('html_defaults', 'mark_when_checked', 'mark_when_checked',
             'str'),
            ('html_defaults', 'bom_view', 'bom_view', 'str'),
            ('html_defaults', 'layer_view', 'layer_view', 'str'),
            ('html_defaults', 'compression', 'no_compression', 'not'),
            ('html_defaults', 'open_browser', 'no_browser', 'not'),
            # General
            ('general', 'bom_dest_dir', 'dest_dir', 'str'),
            ('general', 'bom_name_format', 'name_format', 'str'),
            ('general', 'component_sort_order', 'sort_order', 'str'),
            ('general', 'component_blacklist', 'blacklist', 'str'),
            ('general', 'blacklist_virtual', 'no_blacklist_virtual', 'not'),
            ('general', 'blacklist_empty_val', 'blacklist_empty_val',
             'bool'),
            ('general', 'include_tracks', 'include_tracks', 'bool'),
            ('general', 'include_nets', 'include_nets', 'bool'),
            # Fields
            ('fields', 'show_fields', 'show_fields', 'str'),
            ('fields', 'group_fields', 'group_fields', 'str'),
            ('fields', 'normalize_field_case', 'normalize_field_case',
             'bool'),
            ('fields', 'board_variant_field', 'variant_field', 'str'),
            ('fields', 'board_variant_whitelist', 'variants_whitelist',
             'str'),
            ('fields', 'board_variant_blacklist', 'variants_blacklist',
             'str'),
            ('fields', 'dnp_field', 'dnp_field', 'str'),
        ]

        defaults = {}
        for section, key, dest, kind in ini_options:
            if not ini.has_option(section, key):
                continue
            if kind == 'bool':
                defaults[dest] = ini.getboolean(section, key)
            elif kind == 'not':
                defaults[dest] = not ini.getboolean(section, key)
            else:
                defaults[dest] = ini.get(section, key)

        # The ini stores rotation in multiples of 5 degrees, the command
        # line option takes degrees.
        if ini.has_option('html_defaults', 'board_rotation'):
            defaults['board_rotation'] = \
                ini.getint('html_defaults', 'board_rotation') * 5

        # migration from previous settings
        if defaults.get('highlight_pin1') == '0':
            defaults['highlight_pin1'] = 'none'
        if defaults.get('highlight_pin1') == '1':
            defaults['highlight_pin1'] = 'all'

        return defaults

    def set_from_args(self, args):
        # type: (argparse.Namespace) -> None
        self.kicad_variant = args.kicad_variant

        # Html
        self.dark_mode = args.dark_mode
        self.show_pads = not args.hide_pads
        self.show_fabrication = args.show_fabrication
        self.show_silkscreen = not args.hide_silkscreen
        self.highlight_pin1 = args.highlight_pin1
        self.redraw_on_drag = not args.no_redraw_on_drag
        self.highlight_row_on_click = args.highlight_row_on_click
        # Stored in 5 degree steps, wrap to -180..180 range
        self.board_rotation = args.board_rotation // 5
        if not -36 <= self.board_rotation <= 36:
            self.board_rotation = (self.board_rotation + 36) % 72 - 36
        self.offset_back_rotation = args.offset_back_rotation
        self.checkboxes = args.checkboxes
        self.mark_when_checked = args.mark_when_checked
        self.bom_view = args.bom_view
        self.layer_view = args.layer_view
        self.compression = not args.no_compression
        self.open_browser = not args.no_browser

        # General
        self.bom_dest_dir = args.dest_dir
        self.bom_name_format = args.name_format
        self.component_sort_order = self._split(args.sort_order)
        self.component_blacklist = self._split(args.blacklist)
        self.blacklist_virtual = not args.no_blacklist_virtual
        self.blacklist_empty_val = args.blacklist_empty_val
        self.include_tracks = args.include_tracks
        self.include_nets = args.include_nets

        # Fields
        self.extra_data_file = args.extra_data_file or args.netlist_file
        if args.extra_fields is not None:
            self.show_fields = self.default_show_group_fields + \
                self._split(args.extra_fields)
            self.group_fields = self.show_fields
        else:
            self.show_fields = self._split(args.show_fields)
            self.group_fields = self._split(args.group_fields)
        self.normalize_field_case = args.normalize_field_case
        self.board_variant_field = args.variant_field
        self.board_variant_whitelist = self._split(args.variants_whitelist)
        self.board_variant_blacklist = self._split(args.variants_blacklist)
        self.dnp_field = args.dnp_field
        self.custom_metadata = args.custom_metadata

    def get_html_config(self):
        import json
        d = {f: getattr(self, f) for f in self.html_config_fields}
        d["fields"] = self.show_fields
        return json.dumps(d)
