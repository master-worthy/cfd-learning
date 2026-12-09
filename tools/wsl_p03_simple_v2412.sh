set +u; source /usr/lib/openfoam/openfoam2412/etc/bashrc
W=$HOME/p03-2412; rm -rf $W; cp -r "/mnt/e/Programming Projects/CFD Learning/cfd-learning/cases/L1-P03/openfoam-esi/developing-simpleFoam" $W; cd $W; chmod +x Allrun
sed -i -E "s/\(([0-9]+) ([0-9]+) 1\) simpleGrading/(300 20 1) simpleGrading/" system/blockMeshDict
echo "$WM_PROJECT_VERSION"; nice -n 19 ./Allrun >/dev/null; grep converged log.simpleFoam; t=$(ls postProcessing/sampleLines); cp postProcessing/sampleLines/$t/centreline_p_U.xy "/mnt/e/Programming Projects/CFD Learning/ref2412/p03_simple20_apt2412.xy"
