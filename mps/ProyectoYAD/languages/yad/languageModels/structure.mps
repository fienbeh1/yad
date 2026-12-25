<?xml version="1.0" encoding="UTF-8"?>
<model ref="r:1a2b3c4d-0001-4e00-8a01-000000000001(mx.unadmexico.yad.structure)">
  <persistence version="9" />
  <languages>
    <devkit ref="78434eb8-b0e5-444b-850d-e7c4ad2da9ab(jetbrains.mps.devkit.aspect.structure)" />
  </languages>
  <imports>
    <import index="tpck" ref="r:00000000-0000-4000-0000-011c89590288(jetbrains.mps.lang.core.structure)" implicit="true" />
  </imports>
  <registry>
    <language id="c72da2b9-7cce-4447-8389-f407dc1158b7" name="jetbrains.mps.lang.structure">
      <concept id="1169125787135" name="jetbrains.mps.lang.structure.structure.AbstractConceptDeclaration" flags="ig" index="PkWjJ">
        <property id="6714410169261853888" name="conceptId" index="EcuMT" />
        <property id="4628067390765956802" name="abstract" index="R5$K7" />
        <property id="5092175715804935370" name="conceptAlias" index="34LRSv" />
        <child id="1071489727083" name="linkDeclaration" index="1TKVEi" />
        <child id="1071489727084" name="propertyDeclaration" index="1TKVEl" />
      </concept>
      <concept id="1169127622168" name="jetbrains.mps.lang.structure.structure.InterfaceConceptReference" flags="ig" index="PrWs8">
        <reference id="1169127628841" name="intfc" index="PrY4T" />
      </concept>
      <concept id="1071489090640" name="jetbrains.mps.lang.structure.structure.ConceptDeclaration" flags="ig" index="1TIwiD">
        <property id="1096454100552" name="rootable" index="19KtqR" />
        <reference id="1071489389519" name="extends" index="1TJDcQ" />
        <child id="1169129564478" name="implements" index="PzmwI" />
      </concept>
      <concept id="1071489288299" name="jetbrains.mps.lang.structure.structure.PropertyDeclaration" flags="ig" index="1TJgyi">
        <property id="241647608299431129" name="propertyId" index="IQ2nx" />
        <reference id="1082985295845" name="dataType" index="AX2Wp" />
      </concept>
      <concept id="1071489288298" name="jetbrains.mps.lang.structure.structure.LinkDeclaration" flags="ig" index="1TJgyj">
        <property id="1071599776563" name="role" index="20kJfa" />
        <property id="1071599893252" name="sourceCardinality" index="20lbJX" />
        <property id="1071599937831" name="metaClass" index="20lmBu" />
        <property id="241647608299431140" name="linkId" index="IQ2ns" />
        <reference id="1071599976176" name="target" index="20lvS9" />
      </concept>
    </language>
    <language id="ceab5195-25ea-4f22-9b92-103b95ca8c0c" name="jetbrains.mps.lang.core">
      <concept id="1169194658468" name="jetbrains.mps.lang.core.structure.INamedConcept" flags="ngI" index="TrEIO">
        <property id="1169194664001" name="name" index="TrG5h" />
      </concept>
    </language>
  </registry>
  <node concept="1TIwiD" id="1bES9M01">
    <property role="19KtqR" value="true" />
    <property role="TrG5h" value="ProgramaYad" />
    <property role="EcuMT" value="7300000001" />
    <ref role="1TJDcQ" to="tpck:gw2VY9q" resolve="BaseConcept" />
    <node concept="PrWs8" id="80ezvK1" role="PzmwI">
      <ref role="PrY4T" to="tpck:h0TrEE$" resolve="INamedConcept" />
    </node>
    <node concept="1TJgyj" id="1e_95f01" role="1TKVEi">
      <property role="20lmBu" value="fLJjDmT/aggregation" />
      <property role="20kJfa" value="sentencia" />
      <property role="20lbJX" value="fLJekj5/0..n" />
      <property role="IQ2ns" value="7500000001" />
      <ref role="20lvS9" node="1bES9M02" resolve="Sentencia" />
    </node>
  </node>
  <node concept="1TIwiD" id="1bES9M02">
    <property role="R5$K7" value="true" />
    <property role="TrG5h" value="Sentencia" />
    <property role="EcuMT" value="7300000002" />
    <ref role="1TJDcQ" to="tpck:gw2VY9q" resolve="BaseConcept" />
  </node>
  <node concept="1TIwiD" id="1bES9M03">
    <property role="TrG5h" value="CabeceraNivel" />
    <property role="EcuMT" value="7300000003" />
    <ref role="1TJDcQ" node="1bES9M02" resolve="Sentencia" />
    <node concept="1TJgyi" id="1d80Bww1" role="1TKVEl">
      <property role="TrG5h" value="nivel" />
      <property role="IQ2nx" value="7400000001" />
      <ref role="AX2Wp" to="tpck:fKAOsGN" resolve="string" />
    </node>
  </node>
  <node concept="1TIwiD" id="1bES9M04">
    <property role="TrG5h" value="Mostrar" />
    <property role="EcuMT" value="7300000004" />
    <ref role="1TJDcQ" node="1bES9M02" resolve="Sentencia" />
    <node concept="1TJgyj" id="1e_95f02" role="1TKVEi">
      <property role="20lmBu" value="fLJjDmT/aggregation" />
      <property role="20kJfa" value="expression" />
      <property role="20lbJX" value="fLJekj4/1" />
      <property role="IQ2ns" value="7500000002" />
      <ref role="20lvS9" node="1bES9M0b" resolve="Expresion" />
    </node>
  </node>
  <node concept="1TIwiD" id="1bES9M05">
    <property role="TrG5h" value="Asignacion" />
    <property role="EcuMT" value="7300000005" />
    <ref role="1TJDcQ" node="1bES9M02" resolve="Sentencia" />
    <node concept="1TJgyj" id="1e_95f03" role="1TKVEi">
      <property role="20lmBu" value="fLJjDmT/aggregation" />
      <property role="20kJfa" value="expression" />
      <property role="20lbJX" value="fLJekj4/1" />
      <property role="IQ2ns" value="7500000003" />
      <ref role="20lvS9" node="1bES9M0b" resolve="Expresion" />
    </node>
    <node concept="1TJgyi" id="1d80Bww2" role="1TKVEl">
      <property role="TrG5h" value="variable" />
      <property role="IQ2nx" value="7400000002" />
      <ref role="AX2Wp" to="tpck:fKAOsGN" resolve="string" />
    </node>
  </node>
  <node concept="1TIwiD" id="1bES9M06">
    <property role="TrG5h" value="Si" />
    <property role="EcuMT" value="7300000006" />
    <ref role="1TJDcQ" node="1bES9M02" resolve="Sentencia" />
    <node concept="1TJgyj" id="1e_95f04" role="1TKVEi">
      <property role="20lmBu" value="fLJjDmT/aggregation" />
      <property role="20kJfa" value="condicion" />
      <property role="20lbJX" value="fLJekj4/1" />
      <property role="IQ2ns" value="7500000004" />
      <ref role="20lvS9" node="1bES9M0b" resolve="Expresion" />
    </node>
    <node concept="1TJgyj" id="1e_95f05" role="1TKVEi">
      <property role="20lmBu" value="fLJjDmT/aggregation" />
      <property role="20kJfa" value="entonces" />
      <property role="20lbJX" value="fLJekj5/0..n" />
      <property role="IQ2ns" value="7500000005" />
      <ref role="20lvS9" node="1bES9M02" resolve="Sentencia" />
    </node>
  </node>
  <node concept="1TIwiD" id="1bES9M07">
    <property role="TrG5h" value="Sino" />
    <property role="EcuMT" value="7300000007" />
    <ref role="1TJDcQ" node="1bES9M02" resolve="Sentencia" />
    <node concept="1TJgyj" id="1e_95f06" role="1TKVEi">
      <property role="20lmBu" value="fLJjDmT/aggregation" />
      <property role="20kJfa" value="cuerpo" />
      <property role="20lbJX" value="fLJekj5/0..n" />
      <property role="IQ2ns" value="7500000006" />
      <ref role="20lvS9" node="1bES9M02" resolve="Sentencia" />
    </node>
  </node>
  <node concept="1TIwiD" id="1bES9M08">
    <property role="TrG5h" value="Para" />
    <property role="EcuMT" value="7300000008" />
    <ref role="1TJDcQ" node="1bES9M02" resolve="Sentencia" />
    <node concept="1TJgyj" id="1e_95f07" role="1TKVEi">
      <property role="20lmBu" value="fLJjDmT/aggregation" />
      <property role="20kJfa" value="desde" />
      <property role="20lbJX" value="fLJekj4/1" />
      <property role="IQ2ns" value="7500000007" />
      <ref role="20lvS9" node="1bES9M0b" resolve="Expresion" />
    </node>
    <node concept="1TJgyj" id="1e_95f08" role="1TKVEi">
      <property role="20lmBu" value="fLJjDmT/aggregation" />
      <property role="20kJfa" value="hasta" />
      <property role="20lbJX" value="fLJekj4/1" />
      <property role="IQ2ns" value="7500000008" />
      <ref role="20lvS9" node="1bES9M0b" resolve="Expresion" />
    </node>
    <node concept="1TJgyj" id="1e_95f09" role="1TKVEi">
      <property role="20lmBu" value="fLJjDmT/aggregation" />
      <property role="20kJfa" value="cuerpo" />
      <property role="20lbJX" value="fLJekj5/0..n" />
      <property role="IQ2ns" value="7500000009" />
      <ref role="20lvS9" node="1bES9M02" resolve="Sentencia" />
    </node>
    <node concept="1TJgyi" id="1d80Bww3" role="1TKVEl">
      <property role="TrG5h" value="variable" />
      <property role="IQ2nx" value="7400000003" />
      <ref role="AX2Wp" to="tpck:fKAOsGN" resolve="string" />
    </node>
  </node>
  <node concept="1TIwiD" id="1bES9M09">
    <property role="TrG5h" value="Mientras" />
    <property role="EcuMT" value="7300000009" />
    <ref role="1TJDcQ" node="1bES9M02" resolve="Sentencia" />
    <node concept="1TJgyj" id="1e_95f0a" role="1TKVEi">
      <property role="20lmBu" value="fLJjDmT/aggregation" />
      <property role="20kJfa" value="condicion" />
      <property role="20lbJX" value="fLJekj4/1" />
      <property role="IQ2ns" value="7500000010" />
      <ref role="20lvS9" node="1bES9M0b" resolve="Expresion" />
    </node>
    <node concept="1TJgyj" id="1e_95f0b" role="1TKVEi">
      <property role="20lmBu" value="fLJjDmT/aggregation" />
      <property role="20kJfa" value="cuerpo" />
      <property role="20lbJX" value="fLJekj5/0..n" />
      <property role="IQ2ns" value="7500000011" />
      <ref role="20lvS9" node="1bES9M02" resolve="Sentencia" />
    </node>
  </node>
  <node concept="1TIwiD" id="1bES9M0a">
    <property role="TrG5h" value="Continuar" />
    <property role="EcuMT" value="7300000010" />
    <ref role="1TJDcQ" node="1bES9M02" resolve="Sentencia" />
  </node>
  <node concept="1TIwiD" id="1bES9M0b">
    <property role="R5$K7" value="true" />
    <property role="TrG5h" value="Expresion" />
    <property role="EcuMT" value="7300000011" />
    <ref role="1TJDcQ" to="tpck:gw2VY9q" resolve="BaseConcept" />
  </node>
  <node concept="1TIwiD" id="1bES9M0c">
    <property role="TrG5h" value="Numero" />
    <property role="EcuMT" value="7300000012" />
    <ref role="1TJDcQ" node="1bES9M0b" resolve="Expresion" />
    <node concept="1TJgyi" id="1d80Bww4" role="1TKVEl">
      <property role="TrG5h" value="valor" />
      <property role="IQ2nx" value="7400000004" />
      <ref role="AX2Wp" to="tpck:fKAOsGN" resolve="string" />
    </node>
  </node>
  <node concept="1TIwiD" id="1bES9M0d">
    <property role="TrG5h" value="Texto" />
    <property role="EcuMT" value="7300000013" />
    <ref role="1TJDcQ" node="1bES9M0b" resolve="Expresion" />
    <node concept="1TJgyi" id="1d80Bww5" role="1TKVEl">
      <property role="TrG5h" value="valor" />
      <property role="IQ2nx" value="7400000005" />
      <ref role="AX2Wp" to="tpck:fKAOsGN" resolve="string" />
    </node>
  </node>
  <node concept="1TIwiD" id="1bES9M0e">
    <property role="TrG5h" value="Identificador" />
    <property role="EcuMT" value="7300000014" />
    <ref role="1TJDcQ" node="1bES9M0b" resolve="Expresion" />
    <node concept="1TJgyi" id="1d80Bww6" role="1TKVEl">
      <property role="TrG5h" value="nombre" />
      <property role="IQ2nx" value="7400000006" />
      <ref role="AX2Wp" to="tpck:fKAOsGN" resolve="string" />
    </node>
  </node>
  <node concept="1TIwiD" id="1bES9M0f">
    <property role="TrG5h" value="Agrupacion" />
    <property role="EcuMT" value="7300000015" />
    <ref role="1TJDcQ" node="1bES9M0b" resolve="Expresion" />
    <node concept="1TJgyj" id="1e_95f0c" role="1TKVEi">
      <property role="20lmBu" value="fLJjDmT/aggregation" />
      <property role="20kJfa" value="interior" />
      <property role="20lbJX" value="fLJekj4/1" />
      <property role="IQ2ns" value="7500000012" />
      <ref role="20lvS9" node="1bES9M0b" resolve="Expresion" />
    </node>
  </node>
  <node concept="1TIwiD" id="1bES9M0g">
    <property role="TrG5h" value="OperacionBinaria" />
    <property role="EcuMT" value="7300000016" />
    <ref role="1TJDcQ" node="1bES9M0b" resolve="Expresion" />
    <node concept="1TJgyj" id="1e_95f0d" role="1TKVEi">
      <property role="20lmBu" value="fLJjDmT/aggregation" />
      <property role="20kJfa" value="izquierda" />
      <property role="20lbJX" value="fLJekj4/1" />
      <property role="IQ2ns" value="7500000013" />
      <ref role="20lvS9" node="1bES9M0b" resolve="Expresion" />
    </node>
    <node concept="1TJgyj" id="1e_95f0e" role="1TKVEi">
      <property role="20lmBu" value="fLJjDmT/aggregation" />
      <property role="20kJfa" value="derecha" />
      <property role="20lbJX" value="fLJekj4/1" />
      <property role="IQ2ns" value="7500000014" />
      <ref role="20lvS9" node="1bES9M0b" resolve="Expresion" />
    </node>
    <node concept="1TJgyi" id="1d80Bww7" role="1TKVEl">
      <property role="TrG5h" value="operador" />
      <property role="IQ2nx" value="7400000007" />
      <ref role="AX2Wp" to="tpck:fKAOsGN" resolve="string" />
    </node>
  </node>
  <node concept="1TIwiD" id="1bES9M0h">
    <property role="TrG5h" value="OperacionUnaria" />
    <property role="EcuMT" value="7300000017" />
    <ref role="1TJDcQ" node="1bES9M0b" resolve="Expresion" />
    <node concept="1TJgyj" id="1e_95f0f" role="1TKVEi">
      <property role="20lmBu" value="fLJjDmT/aggregation" />
      <property role="20kJfa" value="operando" />
      <property role="20lbJX" value="fLJekj4/1" />
      <property role="IQ2ns" value="7500000015" />
      <ref role="20lvS9" node="1bES9M0b" resolve="Expresion" />
    </node>
    <node concept="1TJgyi" id="1d80Bww8" role="1TKVEl">
      <property role="TrG5h" value="operador" />
      <property role="IQ2nx" value="7400000008" />
      <ref role="AX2Wp" to="tpck:fKAOsGN" resolve="string" />
    </node>
  </node>
  <node concept="1TIwiD" id="1bES9M0i">
    <property role="TrG5h" value="LlamadaFuncion" />
    <property role="EcuMT" value="7300000018" />
    <ref role="1TJDcQ" node="1bES9M0b" resolve="Expresion" />
    <node concept="1TJgyj" id="1e_95f0g" role="1TKVEi">
      <property role="20lmBu" value="fLJjDmT/aggregation" />
      <property role="20kJfa" value="argumento" />
      <property role="20lbJX" value="fLJekj5/0..n" />
      <property role="IQ2ns" value="7500000016" />
      <ref role="20lvS9" node="1bES9M0b" resolve="Expresion" />
    </node>
    <node concept="1TJgyi" id="1d80Bww9" role="1TKVEl">
      <property role="TrG5h" value="funcion" />
      <property role="IQ2nx" value="7400000009" />
      <ref role="AX2Wp" to="tpck:fKAOsGN" resolve="string" />
    </node>
  </node>
  <node concept="1TIwiD" id="1bES9M0j">
    <property role="TrG5h" value="VectorLiteral" />
    <property role="EcuMT" value="7300000019" />
    <ref role="1TJDcQ" node="1bES9M0b" resolve="Expresion" />
    <node concept="1TJgyj" id="1e_95f0h" role="1TKVEi">
      <property role="20lmBu" value="fLJjDmT/aggregation" />
      <property role="20kJfa" value="elemento" />
      <property role="20lbJX" value="fLJekj5/0..n" />
      <property role="IQ2ns" value="7500000017" />
      <ref role="20lvS9" node="1bES9M0b" resolve="Expresion" />
    </node>
  </node>
  <node concept="1TIwiD" id="1bES9M0k">
    <property role="TrG5h" value="MatrizLiteral" />
    <property role="EcuMT" value="7300000020" />
    <ref role="1TJDcQ" node="1bES9M0b" resolve="Expresion" />
    <node concept="1TJgyj" id="1e_95f0i" role="1TKVEi">
      <property role="20lmBu" value="fLJjDmT/aggregation" />
      <property role="20kJfa" value="fila" />
      <property role="20lbJX" value="fLJekj5/0..n" />
      <property role="IQ2ns" value="7500000018" />
      <ref role="20lvS9" node="1bES9M0l" resolve="FilaMatriz" />
    </node>
  </node>
  <node concept="1TIwiD" id="1bES9M0l">
    <property role="TrG5h" value="FilaMatriz" />
    <property role="EcuMT" value="7300000021" />
    <ref role="1TJDcQ" to="tpck:gw2VY9q" resolve="BaseConcept" />
    <node concept="1TJgyj" id="1e_95f0j" role="1TKVEi">
      <property role="20lmBu" value="fLJjDmT/aggregation" />
      <property role="20kJfa" value="elemento" />
      <property role="20lbJX" value="fLJekj5/0..n" />
      <property role="IQ2ns" value="7500000019" />
      <ref role="20lvS9" node="1bES9M0b" resolve="Expresion" />
    </node>
  </node>
</model>
