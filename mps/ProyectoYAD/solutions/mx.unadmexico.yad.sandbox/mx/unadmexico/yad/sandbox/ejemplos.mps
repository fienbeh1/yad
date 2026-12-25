<?xml version="1.0" encoding="UTF-8"?>
<model ref="r:1a2b3c4d-0011-4e00-8a01-000000000011(mx.unadmexico.yad.sandbox.ejemplos)">
  <persistence version="9" />
  <languages>
    <use id="6a1d6f0e-2b55-4d3e-9a10-0a1b2c3d4e5f" name="mx.unadmexico.yad" version="0" />
    <use id="ceab5195-25ea-4f22-9b92-103b95ca8c0c" name="jetbrains.mps.lang.core" version="2" />
  </languages>
  <imports />
  <registry>
    <language id="ceab5195-25ea-4f22-9b92-103b95ca8c0c" name="jetbrains.mps.lang.core">
      <concept id="1169194658468" name="jetbrains.mps.lang.core.structure.INamedConcept" flags="ngI" index="TrEIO">
        <property id="1169194664001" name="name" index="TrG5h" />
      </concept>
    </language>
    <language id="6a1d6f0e-2b55-4d3e-9a10-0a1b2c3d4e5f" name="mx.unadmexico.yad">
      <concept id="7300000001" name="mx.unadmexico.yad.structure.ProgramaYad" flags="ng" index="2N7i$0">
        <child id="7500000001" name="sentencia" index="2Z2eG0" />
      </concept>
      <concept id="7300000003" name="mx.unadmexico.yad.structure.CabeceraNivel" flags="ng" index="2N7i$2">
        <property id="7400000001" name="nivel" index="2T4KC0" />
      </concept>
      <concept id="7300000004" name="mx.unadmexico.yad.structure.Mostrar" flags="ng" index="2N7i$5">
        <child id="7500000002" name="expression" index="2Z2eG3" />
      </concept>
      <concept id="7300000005" name="mx.unadmexico.yad.structure.Asignacion" flags="ng" index="2N7i$4">
        <property id="7400000002" name="variable" index="2T4KC3" />
        <child id="7500000003" name="expression" index="2Z2eG2" />
      </concept>
      <concept id="7300000006" name="mx.unadmexico.yad.structure.Si" flags="ng" index="2N7i$7">
        <child id="7500000004" name="condicion" index="2Z2eG5" />
        <child id="7500000005" name="entonces" index="2Z2eG4" />
      </concept>
      <concept id="7300000008" name="mx.unadmexico.yad.structure.Para" flags="ng" index="2N7i$9">
        <property id="7400000003" name="variable" index="2T4KC2" />
        <child id="7500000007" name="desde" index="2Z2eG6" />
        <child id="7500000008" name="hasta" index="2Z2eG9" />
        <child id="7500000009" name="cuerpo" index="2Z2eG8" />
      </concept>
      <concept id="7300000010" name="mx.unadmexico.yad.structure.Continuar" flags="ng" index="2N7i$b" />
      <concept id="7300000012" name="mx.unadmexico.yad.structure.Numero" flags="ng" index="2N7i$d">
        <property id="7400000004" name="valor" index="2T4KC5" />
      </concept>
      <concept id="7300000014" name="mx.unadmexico.yad.structure.Identificador" flags="ng" index="2N7i$f">
        <property id="7400000006" name="nombre" index="2T4KC7" />
      </concept>
      <concept id="7300000016" name="mx.unadmexico.yad.structure.OperacionBinaria" flags="ng" index="2N7i$h">
        <property id="7400000007" name="operador" index="2T4KC6" />
        <child id="7500000013" name="izquierda" index="2Z2eGc" />
        <child id="7500000014" name="derecha" index="2Z2eGf" />
      </concept>
      <concept id="7300000017" name="mx.unadmexico.yad.structure.OperacionUnaria" flags="ng" index="2N7i$g">
        <property id="7400000008" name="operador" index="2T4KC9" />
        <child id="7500000015" name="operando" index="2Z2eGe" />
      </concept>
      <concept id="7300000018" name="mx.unadmexico.yad.structure.LlamadaFuncion" flags="ng" index="2N7i$j">
        <property id="7400000009" name="funcion" index="2T4KC8" />
        <child id="7500000016" name="argumento" index="2Z2eGh" />
      </concept>
      <concept id="7300000019" name="mx.unadmexico.yad.structure.VectorLiteral" flags="ng" index="2N7i$i">
        <child id="7500000017" name="elemento" index="2Z2eGg" />
      </concept>
      <concept id="7300000020" name="mx.unadmexico.yad.structure.MatrizLiteral" flags="ng" index="2N7i$l">
        <child id="7500000018" name="fila" index="2Z2eGj" />
      </concept>
      <concept id="7300000021" name="mx.unadmexico.yad.structure.FilaMatriz" flags="ng" index="2N7i$k">
        <child id="7500000019" name="elemento" index="2Z2eGi" />
      </concept>
    </language>
  </registry>
  <node concept="2N7i$0" id="24r2h7w1">
    <property role="TrG5h" value="VectoresOrtogonales" />
    <node concept="2N7i$2" id="24r2h7w2" role="2Z2eG0">
      <property role="2T4KC0" value="pro" />
    </node>
    <node concept="2N7i$4" id="24r2h7w3" role="2Z2eG0">
      <property role="2T4KC3" value="u" />
      <node concept="2N7i$i" id="24r2h7w4" role="2Z2eG2">
        <node concept="2N7i$d" id="24r2h7w5" role="2Z2eGg">
          <property role="2T4KC5" value="3" />
        </node>
        <node concept="2N7i$d" id="24r2h7w6" role="2Z2eGg">
          <property role="2T4KC5" value="4" />
        </node>
      </node>
    </node>
    <node concept="2N7i$4" id="24r2h7w7" role="2Z2eG0">
      <property role="2T4KC3" value="v" />
      <node concept="2N7i$i" id="24r2h7w8" role="2Z2eG2">
        <node concept="2N7i$g" id="24r2h7w9" role="2Z2eGg">
          <property role="2T4KC9" value="-" />
          <node concept="2N7i$d" id="24r2h7wa" role="2Z2eGe">
            <property role="2T4KC5" value="4" />
          </node>
        </node>
        <node concept="2N7i$d" id="24r2h7wb" role="2Z2eGg">
          <property role="2T4KC5" value="3" />
        </node>
      </node>
    </node>
    <node concept="2N7i$5" id="24r2h7wc" role="2Z2eG0">
      <node concept="2N7i$j" id="24r2h7wd" role="2Z2eG3">
        <property role="2T4KC8" value="punto" />
        <node concept="2N7i$f" id="24r2h7we" role="2Z2eGh">
          <property role="2T4KC7" value="u" />
        </node>
        <node concept="2N7i$f" id="24r2h7wf" role="2Z2eGh">
          <property role="2T4KC7" value="v" />
        </node>
      </node>
    </node>
    <node concept="2N7i$5" id="24r2h7wg" role="2Z2eG0">
      <node concept="2N7i$j" id="24r2h7wh" role="2Z2eG3">
        <property role="2T4KC8" value="angulo" />
        <node concept="2N7i$f" id="24r2h7wi" role="2Z2eGh">
          <property role="2T4KC7" value="u" />
        </node>
        <node concept="2N7i$f" id="24r2h7wj" role="2Z2eGh">
          <property role="2T4KC7" value="v" />
        </node>
      </node>
    </node>
    <node concept="2N7i$5" id="24r2h7wk" role="2Z2eG0">
      <node concept="2N7i$j" id="24r2h7wl" role="2Z2eG3">
        <property role="2T4KC8" value="unitario" />
        <node concept="2N7i$f" id="24r2h7wm" role="2Z2eGh">
          <property role="2T4KC7" value="u" />
        </node>
      </node>
    </node>
  </node>
  <node concept="2N7i$0" id="24r2h7wn">
    <property role="TrG5h" value="CicloConContinuar" />
    <node concept="2N7i$2" id="24r2h7wo" role="2Z2eG0">
      <property role="2T4KC0" value="basico" />
    </node>
    <node concept="2N7i$9" id="24r2h7wp" role="2Z2eG0">
      <property role="2T4KC2" value="k" />
      <node concept="2N7i$d" id="24r2h7wq" role="2Z2eG6">
        <property role="2T4KC5" value="1" />
      </node>
      <node concept="2N7i$d" id="24r2h7wr" role="2Z2eG9">
        <property role="2T4KC5" value="4" />
      </node>
      <node concept="2N7i$7" id="24r2h7ws" role="2Z2eG8">
        <node concept="2N7i$h" id="24r2h7wt" role="2Z2eG5">
          <property role="2T4KC6" value="=" />
          <node concept="2N7i$f" id="24r2h7wu" role="2Z2eGc">
            <property role="2T4KC7" value="k" />
          </node>
          <node concept="2N7i$d" id="24r2h7wv" role="2Z2eGf">
            <property role="2T4KC5" value="2" />
          </node>
        </node>
        <node concept="2N7i$b" id="24r2h7ww" role="2Z2eG4">
        </node>
      </node>
      <node concept="2N7i$5" id="24r2h7wx" role="2Z2eG8">
        <node concept="2N7i$h" id="24r2h7wy" role="2Z2eG3">
          <property role="2T4KC6" value="^" />
          <node concept="2N7i$f" id="24r2h7wz" role="2Z2eGc">
            <property role="2T4KC7" value="k" />
          </node>
          <node concept="2N7i$d" id="24r2h7w$" role="2Z2eGf">
            <property role="2T4KC5" value="2" />
          </node>
        </node>
      </node>
    </node>
  </node>
  <node concept="2N7i$0" id="24r2h7w_">
    <property role="TrG5h" value="SistemaPorGauss" />
    <node concept="2N7i$2" id="24r2h7wA" role="2Z2eG0">
      <property role="2T4KC0" value="pro" />
    </node>
    <node concept="2N7i$4" id="24r2h7wB" role="2Z2eG0">
      <property role="2T4KC3" value="A" />
      <node concept="2N7i$l" id="24r2h7wC" role="2Z2eG2">
        <node concept="2N7i$k" id="24r2h7wD" role="2Z2eGj">
          <node concept="2N7i$d" id="24r2h7wE" role="2Z2eGi">
            <property role="2T4KC5" value="2" />
          </node>
          <node concept="2N7i$d" id="24r2h7wF" role="2Z2eGi">
            <property role="2T4KC5" value="1" />
          </node>
        </node>
        <node concept="2N7i$k" id="24r2h7wG" role="2Z2eGj">
          <node concept="2N7i$d" id="24r2h7wH" role="2Z2eGi">
            <property role="2T4KC5" value="1" />
          </node>
          <node concept="2N7i$g" id="24r2h7wI" role="2Z2eGi">
            <property role="2T4KC9" value="-" />
            <node concept="2N7i$d" id="24r2h7wJ" role="2Z2eGe">
              <property role="2T4KC5" value="1" />
            </node>
          </node>
        </node>
      </node>
    </node>
    <node concept="2N7i$4" id="24r2h7wK" role="2Z2eG0">
      <property role="2T4KC3" value="b" />
      <node concept="2N7i$l" id="24r2h7wL" role="2Z2eG2">
        <node concept="2N7i$k" id="24r2h7wM" role="2Z2eGj">
          <node concept="2N7i$d" id="24r2h7wN" role="2Z2eGi">
            <property role="2T4KC5" value="5" />
          </node>
        </node>
        <node concept="2N7i$k" id="24r2h7wO" role="2Z2eGj">
          <node concept="2N7i$d" id="24r2h7wP" role="2Z2eGi">
            <property role="2T4KC5" value="1" />
          </node>
        </node>
      </node>
    </node>
    <node concept="2N7i$4" id="24r2h7wQ" role="2Z2eG0">
      <property role="2T4KC3" value="x" />
      <node concept="2N7i$j" id="24r2h7wR" role="2Z2eG2">
        <property role="2T4KC8" value="gauss" />
        <node concept="2N7i$f" id="24r2h7wS" role="2Z2eGh">
          <property role="2T4KC7" value="A" />
        </node>
        <node concept="2N7i$f" id="24r2h7wT" role="2Z2eGh">
          <property role="2T4KC7" value="b" />
        </node>
      </node>
    </node>
    <node concept="2N7i$5" id="24r2h7wU" role="2Z2eG0">
      <node concept="2N7i$f" id="24r2h7wV" role="2Z2eG3">
        <property role="2T4KC7" value="x" />
      </node>
    </node>
    <node concept="2N7i$5" id="24r2h7wW" role="2Z2eG0">
      <node concept="2N7i$h" id="24r2h7wX" role="2Z2eG3">
        <property role="2T4KC6" value="*" />
        <node concept="2N7i$f" id="24r2h7wY" role="2Z2eGc">
          <property role="2T4KC7" value="A" />
        </node>
        <node concept="2N7i$f" id="24r2h7wZ" role="2Z2eGf">
          <property role="2T4KC7" value="x" />
        </node>
      </node>
    </node>
  </node>
  <node concept="2N7i$0" id="24r2h7x0">
    <property role="TrG5h" value="ReglaDeCramer" />
    <node concept="2N7i$2" id="24r2h7x1" role="2Z2eG0">
      <property role="2T4KC0" value="pro" />
    </node>
    <node concept="2N7i$4" id="24r2h7x2" role="2Z2eG0">
      <property role="2T4KC3" value="A" />
      <node concept="2N7i$l" id="24r2h7x3" role="2Z2eG2">
        <node concept="2N7i$k" id="24r2h7x4" role="2Z2eGj">
          <node concept="2N7i$d" id="24r2h7x5" role="2Z2eGi">
            <property role="2T4KC5" value="3" />
          </node>
          <node concept="2N7i$d" id="24r2h7x6" role="2Z2eGi">
            <property role="2T4KC5" value="2" />
          </node>
        </node>
        <node concept="2N7i$k" id="24r2h7x7" role="2Z2eGj">
          <node concept="2N7i$d" id="24r2h7x8" role="2Z2eGi">
            <property role="2T4KC5" value="1" />
          </node>
          <node concept="2N7i$g" id="24r2h7x9" role="2Z2eGi">
            <property role="2T4KC9" value="-" />
            <node concept="2N7i$d" id="24r2h7xa" role="2Z2eGe">
              <property role="2T4KC5" value="1" />
            </node>
          </node>
        </node>
      </node>
    </node>
    <node concept="2N7i$4" id="24r2h7xb" role="2Z2eG0">
      <property role="2T4KC3" value="b" />
      <node concept="2N7i$l" id="24r2h7xc" role="2Z2eG2">
        <node concept="2N7i$k" id="24r2h7xd" role="2Z2eGj">
          <node concept="2N7i$d" id="24r2h7xe" role="2Z2eGi">
            <property role="2T4KC5" value="12" />
          </node>
        </node>
        <node concept="2N7i$k" id="24r2h7xf" role="2Z2eGj">
          <node concept="2N7i$d" id="24r2h7xg" role="2Z2eGi">
            <property role="2T4KC5" value="1" />
          </node>
        </node>
      </node>
    </node>
    <node concept="2N7i$5" id="24r2h7xh" role="2Z2eG0">
      <node concept="2N7i$j" id="24r2h7xi" role="2Z2eG3">
        <property role="2T4KC8" value="cramer" />
        <node concept="2N7i$f" id="24r2h7xj" role="2Z2eGh">
          <property role="2T4KC7" value="A" />
        </node>
        <node concept="2N7i$f" id="24r2h7xk" role="2Z2eGh">
          <property role="2T4KC7" value="b" />
        </node>
      </node>
    </node>
    <node concept="2N7i$5" id="24r2h7xl" role="2Z2eG0">
      <node concept="2N7i$j" id="24r2h7xm" role="2Z2eG3">
        <property role="2T4KC8" value="cramer_det" />
        <node concept="2N7i$f" id="24r2h7xn" role="2Z2eGh">
          <property role="2T4KC7" value="A" />
        </node>
        <node concept="2N7i$f" id="24r2h7xo" role="2Z2eGh">
          <property role="2T4KC7" value="b" />
        </node>
      </node>
    </node>
  </node>
  <node concept="2N7i$0" id="24r2h7xp">
    <property role="TrG5h" value="ProductoPuntoCruzYTriple" />
    <node concept="2N7i$2" id="24r2h7xq" role="2Z2eG0">
      <property role="2T4KC0" value="pro" />
    </node>
    <node concept="2N7i$4" id="24r2h7xr" role="2Z2eG0">
      <property role="2T4KC3" value="u" />
      <node concept="2N7i$i" id="24r2h7xs" role="2Z2eG2">
        <node concept="2N7i$d" id="24r2h7xt" role="2Z2eGg">
          <property role="2T4KC5" value="1" />
        </node>
        <node concept="2N7i$d" id="24r2h7xu" role="2Z2eGg">
          <property role="2T4KC5" value="2" />
        </node>
        <node concept="2N7i$d" id="24r2h7xv" role="2Z2eGg">
          <property role="2T4KC5" value="3" />
        </node>
      </node>
    </node>
    <node concept="2N7i$4" id="24r2h7xw" role="2Z2eG0">
      <property role="2T4KC3" value="v" />
      <node concept="2N7i$i" id="24r2h7xx" role="2Z2eG2">
        <node concept="2N7i$d" id="24r2h7xy" role="2Z2eGg">
          <property role="2T4KC5" value="4" />
        </node>
        <node concept="2N7i$d" id="24r2h7xz" role="2Z2eGg">
          <property role="2T4KC5" value="0" />
        </node>
        <node concept="2N7i$g" id="24r2h7x$" role="2Z2eGg">
          <property role="2T4KC9" value="-" />
          <node concept="2N7i$d" id="24r2h7x_" role="2Z2eGe">
            <property role="2T4KC5" value="5" />
          </node>
        </node>
      </node>
    </node>
    <node concept="2N7i$5" id="24r2h7xA" role="2Z2eG0">
      <node concept="2N7i$j" id="24r2h7xB" role="2Z2eG3">
        <property role="2T4KC8" value="punto" />
        <node concept="2N7i$f" id="24r2h7xC" role="2Z2eGh">
          <property role="2T4KC7" value="u" />
        </node>
        <node concept="2N7i$f" id="24r2h7xD" role="2Z2eGh">
          <property role="2T4KC7" value="v" />
        </node>
      </node>
    </node>
    <node concept="2N7i$5" id="24r2h7xE" role="2Z2eG0">
      <node concept="2N7i$j" id="24r2h7xF" role="2Z2eG3">
        <property role="2T4KC8" value="cruz" />
        <node concept="2N7i$f" id="24r2h7xG" role="2Z2eGh">
          <property role="2T4KC7" value="u" />
        </node>
        <node concept="2N7i$f" id="24r2h7xH" role="2Z2eGh">
          <property role="2T4KC7" value="v" />
        </node>
      </node>
    </node>
    <node concept="2N7i$5" id="24r2h7xI" role="2Z2eG0">
      <node concept="2N7i$j" id="24r2h7xJ" role="2Z2eG3">
        <property role="2T4KC8" value="triple" />
        <node concept="2N7i$f" id="24r2h7xK" role="2Z2eGh">
          <property role="2T4KC7" value="u" />
        </node>
        <node concept="2N7i$f" id="24r2h7xL" role="2Z2eGh">
          <property role="2T4KC7" value="v" />
        </node>
        <node concept="2N7i$i" id="24r2h7xM" role="2Z2eGh">
          <node concept="2N7i$d" id="24r2h7xN" role="2Z2eGg">
            <property role="2T4KC5" value="0" />
          </node>
          <node concept="2N7i$d" id="24r2h7xO" role="2Z2eGg">
            <property role="2T4KC5" value="1" />
          </node>
          <node concept="2N7i$d" id="24r2h7xP" role="2Z2eGg">
            <property role="2T4KC5" value="0" />
          </node>
        </node>
      </node>
    </node>
  </node>
</model>
