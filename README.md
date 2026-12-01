# DNNTuplesAK8

## Setup

```bash
cmsrel CMSSW_16_1_3
cd CMSSW_16_1_3/src
cmsenv

git cms-init

# For AK4Puppi ParT w/o PID, lepton PNET and ParT, and TOP weight modifications
git cms-addpkg DataFormats/BTauReco
git cms-addpkg PhysicsTools/PatAlgos
git cms-addpkg PhysicsTools/NanoAOD
git cms-addpkg PhysicsTools/NanoAODTools
git cms-addpkg RecoBTag/Combined
git cms-addpkg RecoBTag/Configuration
git cms-addpkg RecoBTag/FeatureTools
git cms-addpkg RecoBTag/ONNXRuntime

# get the necessary modules from the TOP PAG, modified:
mkdir TopQuarkAnalysis
git clone ssh://git@gitlab.cern.ch:7999/tthcc-run-3/BFragmentationAnalyzer.git TopQuarkAnalysis/BFragmentationAnalyzer -b dev/CMSSW_15_0_17_nanoV15ExtSkim


# now the modified release for TOP weights and AK4Puppi ParT
git cms-merge-topic -u elfontan:elfontan/dev/CMSSW_16_1_3_ScoutProduction 

# and for the leptons (not needed anymore)
# git cms-merge-topic -u JulesVandenbroeck:dev/CMSSW_15_0_17_leptonParT

# get the jet ParT data files
git clone git@github.com:SWuchterl/RecoBTag-Combined-data.git -b dev/CMSSW_15_0_17_nanoV15ExtSkim RecoBTag/Combined/data/

# get the lepton PNET and ParT data files (nearly all)
git clone -b CMSSW_15_0_2_patchX_leptonParT git@github.com:JulesVandenbroeck/PhysicsTools-NanoAOD.git PhysicsTools/NanoAOD/data

# and compile
scram b -j8

# clone this repo into "DeepNTuples" directory
git clone git@github.com:fabio-mon/DNNTuples.git DeepNTuples -b dev/AK15ScoutSV

scram b -j8

```

<!-- 
## Submit jobs via CRAB

**Step 0**: switch to the crab production directory and set up grid proxy, CRAB environment, etc.

```bash
cd $CMSSW_BASE/src/DeepNTuples/Ntupler/run
# set up grid proxy
voms-proxy-init -rfc -voms cms --valid 168:00
# set up CRAB env (must be done after cmsenv)
source /cvmfs/cms.cern.ch/common/crab-setup.sh
```

**Step 1**: use the `crab.py` script to submit the CRAB jobs:

`python crab.py --set-input-dataset -p ../test/DeepNtuplizerAK8.py --site T2_CH_CERN -o /store/user/$USER/DeepNtuples/[version] -t DeepNtuplesAK8-[version] --no-publication -i [ABC].conf -s FileBased -n 5 --work-area crab_projects_[ABC] --send-external [--input_files JEC.db] --dryrun`

These command will perform a "dryrun" to print out the CRAB configuration files. Please check everything is correct (e.g., the output path, version number, requested number of cores, etc.) before submitting the actual jobs. To actually submit the jobs to CRAB, just remove the `--dryrun` option at the end.

**[Note] For the QCD samples use `-n 1 --max-units 20` to run one file per job, and limit the total files per job to 20.**


**Step 2**: check job status

The status of the CRAB jobs can be checked with:

```bash
./crab.py --status --work-area crab_projects_[ABC]
```

Note that this will also resubmit failed jobs automatically.

The crab dashboard can also be used to get a quick overview of the job status:
`https://dashb-cms-job.cern.ch/dashboard/templates/task-analysis`

More options of this `crab.py` script can be found with:

```bash
./crab.py -h
``` -->
