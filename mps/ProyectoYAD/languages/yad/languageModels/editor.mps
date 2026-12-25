<?xml version="1.0" encoding="UTF-8"?>
<model ref="r:1a2b3c4d-0002-4e00-8a01-000000000002(mx.unadmexico.yad.editor)">
  <persistence version="9" />
  <languages>
    <use id="18bc6592-03a6-4e29-a83a-7ff23bde13ba" name="jetbrains.mps.lang.editor" version="15" />
  </languages>
  <imports>
    <import index="yadS" ref="r:1a2b3c4d-0001-4e00-8a01-000000000001(mx.unadmexico.yad.structure)" />
    <import index="tpck" ref="r:00000000-0000-4000-0000-011c89590288(jetbrains.mps.lang.core.structure)" implicit="true" />
  </imports>
  <registry>
    <language id="18bc6592-03a6-4e29-a83a-7ff23bde13ba" name="jetbrains.mps.lang.editor">
      <concept id="1071666914219" name="jetbrains.mps.lang.editor.structure.ConceptEditorDeclaration" flags="ig" index="24kQdi" />
      <concept id="1140524381322" name="jetbrains.mps.lang.editor.structure.CellModel_ListWithRole" flags="ng" index="2czfm3">
        <property id="1140524450557" name="separatorText" index="2czwfO" />
        <child id="1140524464360" name="cellLayout" index="2czzBx" />
        <child id="1140524464359" name="emptyCellModel" index="2czzBI" />
      </concept>
      <concept id="1106270549637" name="jetbrains.mps.lang.editor.structure.CellLayout_Horizontal" flags="nn" index="2iRfu4" />
      <concept id="1106270571710" name="jetbrains.mps.lang.editor.structure.CellLayout_Vertical" flags="nn" index="2iRkQZ" />
      <concept id="1080736578640" name="jetbrains.mps.lang.editor.structure.BaseEditorComponent" flags="ig" index="2wURMF">
        <child id="1080736633877" name="cellModel" index="2wV5jI" />
      </concept>
      <concept id="1139848536355" name="jetbrains.mps.lang.editor.structure.CellModel_WithRole" flags="ng" index="1$h60E">
        <reference id="1140103550593" name="relationDeclaration" index="1NtTu8" />
      </concept>
      <concept id="1073389446423" name="jetbrains.mps.lang.editor.structure.CellModel_Collection" flags="sn" stub="3013115976261988961" index="3EZMnI">
        <child id="1106270802874" name="cellLayout" index="2iSdaV" />
        <child id="1073389446424" name="childCellModel" index="3EZMnx" />
      </concept>
      <concept id="1073389577006" name="jetbrains.mps.lang.editor.structure.CellModel_Constant" flags="sn" stub="3610246225209162225" index="3F0ifn">
        <property id="1073389577007" name="text" index="3F0ifm" />
      </concept>
      <concept id="1073389658414" name="jetbrains.mps.lang.editor.structure.CellModel_Property" flags="sg" stub="730538219796134133" index="3F0A7n" />
      <concept id="1219418625346" name="jetbrains.mps.lang.editor.structure.IStyleContainer" flags="ngI" index="3F0Thp">
        <child id="1219418656006" name="styleItem" index="3F10Kt" />
      </concept>
      <concept id="1073389882823" name="jetbrains.mps.lang.editor.structure.CellModel_RefNode" flags="sg" stub="730538219795960754" index="3F1sOY" />
      <concept id="1073390211982" name="jetbrains.mps.lang.editor.structure.CellModel_RefNodeList" flags="sg" stub="2794558372793454595" index="3F2HdR" />
      <concept id="1166049232041" name="jetbrains.mps.lang.editor.structure.AbstractComponent" flags="ng" index="1XWOmA">
        <reference id="1166049300910" name="conceptDeclaration" index="1XX52x" />
      </concept>
    </language>
  </registry>
  <node concept="24kQdi" id="1hvq0G1B">
    <ref role="1XX52x" to="yadS:1bES9M01" resolve="ProgramaYad" />
    <node concept="3EZMnI" id="1hvq0G07" role="2wV5jI"><node concept="3EZMnI" id="1hvq0G03" role="3EZMnx"><node concept="3F0ifn" id="1hvq0G01" role="3EZMnx"><property role="3F0ifm" value="programa" /></node><node concept="3F0A7n" id="1hvq0G02" role="3EZMnx"><ref role="1NtTu8" to="tpck:h0TrG11" resolve="name" /></node><node concept="2iRfu4" id="1hvq0G04" role="2iSdaV" /></node><node concept="3F2HdR" id="1hvq0G05" role="3EZMnx"><ref role="1NtTu8" node="1e_95f01" resolve="sentencia" /><node concept="2iRkQZ" id="1hvq0G06" role="2czzBx" /></node><node concept="2iRkQZ" id="1hvq0G08" role="2iSdaV" /></node>
  </node>
  <node concept="24kQdi" id="1hvq0G1C">
    <ref role="1XX52x" to="yadS:1bES9M03" resolve="CabeceraNivel" />
    <node concept="3EZMnI" id="1hvq0G0b" role="2wV5jI"><node concept="3F0ifn" id="1hvq0G09" role="3EZMnx"><property role="3F0ifm" value="yad" /></node><node concept="3F0A7n" id="1hvq0G0a" role="3EZMnx"><ref role="1NtTu8" node="1d80Bww1" resolve="nivel" /></node><node concept="2iRfu4" id="1hvq0G0c" role="2iSdaV" /></node>
  </node>
  <node concept="24kQdi" id="1hvq0G1D">
    <ref role="1XX52x" to="yadS:1bES9M04" resolve="Mostrar" />
    <node concept="3EZMnI" id="1hvq0G0f" role="2wV5jI"><node concept="3F0ifn" id="1hvq0G0d" role="3EZMnx"><property role="3F0ifm" value="mostrar" /></node><node concept="3F1sOY" id="1hvq0G0e" role="3EZMnx"><ref role="1NtTu8" node="1e_95f02" resolve="expression" /></node><node concept="2iRfu4" id="1hvq0G0g" role="2iSdaV" /></node>
  </node>
  <node concept="24kQdi" id="1hvq0G1E">
    <ref role="1XX52x" to="yadS:1bES9M05" resolve="Asignacion" />
    <node concept="3EZMnI" id="1hvq0G0k" role="2wV5jI"><node concept="3F0A7n" id="1hvq0G0h" role="3EZMnx"><ref role="1NtTu8" node="1d80Bww2" resolve="variable" /></node><node concept="3F0ifn" id="1hvq0G0i" role="3EZMnx"><property role="3F0ifm" value="=" /></node><node concept="3F1sOY" id="1hvq0G0j" role="3EZMnx"><ref role="1NtTu8" node="1e_95f03" resolve="expression" /></node><node concept="2iRfu4" id="1hvq0G0l" role="2iSdaV" /></node>
  </node>
  <node concept="24kQdi" id="1hvq0G1F">
    <ref role="1XX52x" to="yadS:1bES9M06" resolve="Si" />
    <node concept="3EZMnI" id="1hvq0G0u" role="2wV5jI"><node concept="3EZMnI" id="1hvq0G0o" role="3EZMnx"><node concept="3F0ifn" id="1hvq0G0m" role="3EZMnx"><property role="3F0ifm" value="si" /></node><node concept="3F1sOY" id="1hvq0G0n" role="3EZMnx"><ref role="1NtTu8" node="1e_95f04" resolve="condicion" /></node><node concept="2iRfu4" id="1hvq0G0p" role="2iSdaV" /></node><node concept="3F0ifn" id="1hvq0G0q" role="3EZMnx"><property role="3F0ifm" value="entonces" /></node><node concept="3F2HdR" id="1hvq0G0r" role="3EZMnx"><ref role="1NtTu8" node="1e_95f05" resolve="entonces" /><node concept="2iRkQZ" id="1hvq0G0s" role="2czzBx" /></node><node concept="3F0ifn" id="1hvq0G0t" role="3EZMnx"><property role="3F0ifm" value="fin" /></node><node concept="2iRkQZ" id="1hvq0G0v" role="2iSdaV" /></node>
  </node>
  <node concept="24kQdi" id="1hvq0G1G">
    <ref role="1XX52x" to="yadS:1bES9M07" resolve="Sino" />
    <node concept="3EZMnI" id="1hvq0G0$" role="2wV5jI"><node concept="3F0ifn" id="1hvq0G0w" role="3EZMnx"><property role="3F0ifm" value="sino" /></node><node concept="3F2HdR" id="1hvq0G0x" role="3EZMnx"><ref role="1NtTu8" node="1e_95f06" resolve="cuerpo" /><node concept="2iRkQZ" id="1hvq0G0y" role="2czzBx" /></node><node concept="3F0ifn" id="1hvq0G0z" role="3EZMnx"><property role="3F0ifm" value="fin" /></node><node concept="2iRkQZ" id="1hvq0G0_" role="2iSdaV" /></node>
  </node>
  <node concept="24kQdi" id="1hvq0G1H">
    <ref role="1XX52x" to="yadS:1bES9M08" resolve="Para" />
    <node concept="3EZMnI" id="1hvq0G0L" role="2wV5jI"><node concept="3EZMnI" id="1hvq0G0G" role="3EZMnx"><node concept="3F0ifn" id="1hvq0G0A" role="3EZMnx"><property role="3F0ifm" value="para" /></node><node concept="3F0A7n" id="1hvq0G0B" role="3EZMnx"><ref role="1NtTu8" node="1d80Bww3" resolve="variable" /></node><node concept="3F0ifn" id="1hvq0G0C" role="3EZMnx"><property role="3F0ifm" value="=" /></node><node concept="3F1sOY" id="1hvq0G0D" role="3EZMnx"><ref role="1NtTu8" node="1e_95f07" resolve="desde" /></node><node concept="3F0ifn" id="1hvq0G0E" role="3EZMnx"><property role="3F0ifm" value="hasta" /></node><node concept="3F1sOY" id="1hvq0G0F" role="3EZMnx"><ref role="1NtTu8" node="1e_95f08" resolve="hasta" /></node><node concept="2iRfu4" id="1hvq0G0H" role="2iSdaV" /></node><node concept="3F2HdR" id="1hvq0G0I" role="3EZMnx"><ref role="1NtTu8" node="1e_95f09" resolve="cuerpo" /><node concept="2iRkQZ" id="1hvq0G0J" role="2czzBx" /></node><node concept="3F0ifn" id="1hvq0G0K" role="3EZMnx"><property role="3F0ifm" value="fin" /></node><node concept="2iRkQZ" id="1hvq0G0M" role="2iSdaV" /></node>
  </node>
  <node concept="24kQdi" id="1hvq0G1I">
    <ref role="1XX52x" to="yadS:1bES9M09" resolve="Mientras" />
    <node concept="3EZMnI" id="1hvq0G0U" role="2wV5jI"><node concept="3EZMnI" id="1hvq0G0P" role="3EZMnx"><node concept="3F0ifn" id="1hvq0G0N" role="3EZMnx"><property role="3F0ifm" value="mientras" /></node><node concept="3F1sOY" id="1hvq0G0O" role="3EZMnx"><ref role="1NtTu8" node="1e_95f0a" resolve="condicion" /></node><node concept="2iRfu4" id="1hvq0G0Q" role="2iSdaV" /></node><node concept="3F2HdR" id="1hvq0G0R" role="3EZMnx"><ref role="1NtTu8" node="1e_95f0b" resolve="cuerpo" /><node concept="2iRkQZ" id="1hvq0G0S" role="2czzBx" /></node><node concept="3F0ifn" id="1hvq0G0T" role="3EZMnx"><property role="3F0ifm" value="fin" /></node><node concept="2iRkQZ" id="1hvq0G0V" role="2iSdaV" /></node>
  </node>
  <node concept="24kQdi" id="1hvq0G1L">
    <ref role="1XX52x" to="yadS:1bES9M0a" resolve="Continuar" />
    <node concept="3EZMnI" id="1hvq0G1J" role="2wV5jI"><node concept="3F0ifn" id="1hvq0G0W" role="3EZMnx"><property role="3F0ifm" value="continuar" /></node><node concept="2iRfu4" id="1hvq0G1K" role="2iSdaV" /></node>
  </node>
  <node concept="24kQdi" id="1hvq0G1O">
    <ref role="1XX52x" to="yadS:1bES9M0c" resolve="Numero" />
    <node concept="3EZMnI" id="1hvq0G1M" role="2wV5jI"><node concept="3F0A7n" id="1hvq0G0X" role="3EZMnx"><ref role="1NtTu8" node="1d80Bww4" resolve="valor" /></node><node concept="2iRfu4" id="1hvq0G1N" role="2iSdaV" /></node>
  </node>
  <node concept="24kQdi" id="1hvq0G1P">
    <ref role="1XX52x" to="yadS:1bES9M0d" resolve="Texto" />
    <node concept="3EZMnI" id="1hvq0G11" role="2wV5jI"><node concept="3F0ifn" id="1hvq0G0Y" role="3EZMnx"><property role="3F0ifm" value='"' /></node><node concept="3F0A7n" id="1hvq0G0Z" role="3EZMnx"><ref role="1NtTu8" node="1d80Bww5" resolve="valor" /></node><node concept="3F0ifn" id="1hvq0G10" role="3EZMnx"><property role="3F0ifm" value='"' /></node><node concept="2iRfu4" id="1hvq0G12" role="2iSdaV" /></node>
  </node>
  <node concept="24kQdi" id="1hvq0G1S">
    <ref role="1XX52x" to="yadS:1bES9M0e" resolve="Identificador" />
    <node concept="3EZMnI" id="1hvq0G1Q" role="2wV5jI"><node concept="3F0A7n" id="1hvq0G13" role="3EZMnx"><ref role="1NtTu8" node="1d80Bww6" resolve="nombre" /></node><node concept="2iRfu4" id="1hvq0G1R" role="2iSdaV" /></node>
  </node>
  <node concept="24kQdi" id="1hvq0G1T">
    <ref role="1XX52x" to="yadS:1bES9M0f" resolve="Agrupacion" />
    <node concept="3EZMnI" id="1hvq0G17" role="2wV5jI"><node concept="3F0ifn" id="1hvq0G14" role="3EZMnx"><property role="3F0ifm" value="(" /></node><node concept="3F1sOY" id="1hvq0G15" role="3EZMnx"><ref role="1NtTu8" node="1e_95f0c" resolve="interior" /></node><node concept="3F0ifn" id="1hvq0G16" role="3EZMnx"><property role="3F0ifm" value=")" /></node><node concept="2iRfu4" id="1hvq0G18" role="2iSdaV" /></node>
  </node>
  <node concept="24kQdi" id="1hvq0G1U">
    <ref role="1XX52x" to="yadS:1bES9M0g" resolve="OperacionBinaria" />
    <node concept="3EZMnI" id="1hvq0G1c" role="2wV5jI"><node concept="3F1sOY" id="1hvq0G19" role="3EZMnx"><ref role="1NtTu8" node="1e_95f0d" resolve="izquierda" /></node><node concept="3F0A7n" id="1hvq0G1a" role="3EZMnx"><ref role="1NtTu8" node="1d80Bww7" resolve="operador" /></node><node concept="3F1sOY" id="1hvq0G1b" role="3EZMnx"><ref role="1NtTu8" node="1e_95f0e" resolve="derecha" /></node><node concept="2iRfu4" id="1hvq0G1d" role="2iSdaV" /></node>
  </node>
  <node concept="24kQdi" id="1hvq0G1V">
    <ref role="1XX52x" to="yadS:1bES9M0h" resolve="OperacionUnaria" />
    <node concept="3EZMnI" id="1hvq0G1g" role="2wV5jI"><node concept="3F0A7n" id="1hvq0G1e" role="3EZMnx"><ref role="1NtTu8" node="1d80Bww8" resolve="operador" /></node><node concept="3F1sOY" id="1hvq0G1f" role="3EZMnx"><ref role="1NtTu8" node="1e_95f0f" resolve="operando" /></node><node concept="2iRfu4" id="1hvq0G1h" role="2iSdaV" /></node>
  </node>
  <node concept="24kQdi" id="1hvq0G1W">
    <ref role="1XX52x" to="yadS:1bES9M0i" resolve="LlamadaFuncion" />
    <node concept="3EZMnI" id="1hvq0G1n" role="2wV5jI"><node concept="3F0A7n" id="1hvq0G1i" role="3EZMnx"><ref role="1NtTu8" node="1d80Bww9" resolve="funcion" /></node><node concept="3F0ifn" id="1hvq0G1j" role="3EZMnx"><property role="3F0ifm" value="(" /></node><node concept="3F2HdR" id="1hvq0G1k" role="3EZMnx"><property role="2czwfO" value=", " /><ref role="1NtTu8" node="1e_95f0g" resolve="argumento" /><node concept="2iRfu4" id="1hvq0G1l" role="2czzBx" /></node><node concept="3F0ifn" id="1hvq0G1m" role="3EZMnx"><property role="3F0ifm" value=")" /></node><node concept="2iRfu4" id="1hvq0G1o" role="2iSdaV" /></node>
  </node>
  <node concept="24kQdi" id="1hvq0G1X">
    <ref role="1XX52x" to="yadS:1bES9M0j" resolve="VectorLiteral" />
    <node concept="3EZMnI" id="1hvq0G1t" role="2wV5jI"><node concept="3F0ifn" id="1hvq0G1p" role="3EZMnx"><property role="3F0ifm" value="[" /></node><node concept="3F2HdR" id="1hvq0G1q" role="3EZMnx"><property role="2czwfO" value=", " /><ref role="1NtTu8" node="1e_95f0h" resolve="elemento" /><node concept="2iRfu4" id="1hvq0G1r" role="2czzBx" /></node><node concept="3F0ifn" id="1hvq0G1s" role="3EZMnx"><property role="3F0ifm" value="]" /></node><node concept="2iRfu4" id="1hvq0G1u" role="2iSdaV" /></node>
  </node>
  <node concept="24kQdi" id="1hvq0G1Y">
    <ref role="1XX52x" to="yadS:1bES9M0k" resolve="MatrizLiteral" />
    <node concept="3EZMnI" id="1hvq0G1z" role="2wV5jI"><node concept="3F0ifn" id="1hvq0G1v" role="3EZMnx"><property role="3F0ifm" value="[" /></node><node concept="3F2HdR" id="1hvq0G1w" role="3EZMnx"><property role="2czwfO" value="; " /><ref role="1NtTu8" node="1e_95f0i" resolve="fila" /><node concept="2iRfu4" id="1hvq0G1x" role="2czzBx" /></node><node concept="3F0ifn" id="1hvq0G1y" role="3EZMnx"><property role="3F0ifm" value="]" /></node><node concept="2iRfu4" id="1hvq0G1$" role="2iSdaV" /></node>
  </node>
  <node concept="24kQdi" id="1hvq0G21">
    <ref role="1XX52x" to="yadS:1bES9M0l" resolve="FilaMatriz" />
    <node concept="3EZMnI" id="1hvq0G1Z" role="2wV5jI"><node concept="3F2HdR" id="1hvq0G1_" role="3EZMnx"><property role="2czwfO" value=", " /><ref role="1NtTu8" node="1e_95f0j" resolve="elemento" /><node concept="2iRfu4" id="1hvq0G1A" role="2czzBx" /></node><node concept="2iRfu4" id="1hvq0G20" role="2iSdaV" /></node>
  </node>
</model>
