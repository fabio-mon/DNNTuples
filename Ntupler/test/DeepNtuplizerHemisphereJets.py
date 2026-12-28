import FWCore.ParameterSet.Config as cms

# DeepNtuplizer for the transverse-thrust hemisphere jets (offline
# collection from packedPFCandidates with PUPPI weights). Analogous to
# DeepNtuplizerAK8.py.
# The jets carry the tagger/regression scores of the AK15 models embedded as
# pat-jet b-discriminators.
#
# test command: cmsRun DeepNtuplizerHemisphereJets.py maxEvents=100

from FWCore.ParameterSet.VarParsing import VarParsing
options = VarParsing('analysis')

options.outputFile = 'output.root'
options.inputFiles = 'file:/eos/cms/store/cmst3/user/fmonti/VBF_XtoVV/miniaod/VBF_XtoVV_SingletModel_M_1000_RelWidth_0p01_TuneCP5_13p6TeV_madgraph-pythia8/RunIII2024Summer24MiniAODv6_PrivateMC/260612_080946/0000/mini_1.root'
options.maxEvents = -1

options.register('skipEvents', 0, VarParsing.multiplicity.singleton, VarParsing.varType.int, "skip N events")
options.register('inputDataset', '', VarParsing.multiplicity.singleton, VarParsing.varType.string, "Input dataset")
options.register('isTrainSample', True, VarParsing.multiplicity.singleton, VarParsing.varType.bool, "if the sample is used for training")
options.register('addMET', False, VarParsing.multiplicity.singleton, VarParsing.varType.bool, "add MET vars to output file")
options.register('addLowLevel', True, VarParsing.multiplicity.singleton, VarParsing.varType.bool, "add low-level vars to output file")
options.register('isMDTagger', True, VarParsing.multiplicity.singleton, VarParsing.varType.bool, "use MD tagger categorisation")
options.register('keepAllEvents', False, VarParsing.multiplicity.singleton, VarParsing.varType.bool, "keep all events for QCD and ttbar when creating inference dataset (isTrainSample=False)")
options.register('adhocFixMode', 0, VarParsing.multiplicity.singleton, VarParsing.varType.int, "ad-hoc fix mode")

options.parseArguments()

assert options.inputDataset == '' and len(options.inputFiles) == 1, 'Only run interactively with file len=1'
print("Running", options.inputFiles)

# ---------------------------------------------------------
process = cms.Process("DNNFiller")

process.load('FWCore.MessageService.MessageLogger_cfi')
process.MessageLogger.cerr.FwkReport.reportEvery = 1000
process.options = cms.untracked.PSet(
    allowUnscheduled=cms.untracked.bool(True),
    wantSummary=cms.untracked.bool(False)
)
print('Using output file ' + options.outputFile)
process.TFileService = cms.Service("TFileService", fileName=cms.string(options.outputFile))
process.maxEvents = cms.untracked.PSet(input=cms.untracked.int32(options.maxEvents))
process.source = cms.Source('PoolSource',
                            fileNames=cms.untracked.vstring(options.inputFiles),
                            skipEvents=cms.untracked.uint32(options.skipEvents))
# ---------------------------------------------------------
process.load("FWCore.MessageService.MessageLogger_cfi")
process.load("Configuration.EventContent.EventContent_cff")
process.load('Configuration.StandardSequences.Services_cff')
process.load('Configuration.StandardSequences.GeometryRecoDB_cff')
process.load('Configuration.StandardSequences.MagneticField_cff')
process.load('Configuration.StandardSequences.FrontierConditions_GlobalTag_cff')
process.load("TrackingTools.TransientTrack.TransientTrackBuilder_cfi")
from Configuration.AlCa.GlobalTag import GlobalTag
process.GlobalTag = GlobalTag(process.GlobalTag, '150X_mcRun3_2024_realistic_v2', '')
print('Using global tag', process.GlobalTag.globaltag)

# ---------------------------------------------------------
from PhysicsTools.PatAlgos.tools.helpers import getPatAlgosToolsTask
patTask = getPatAlgosToolsTask(process)

from NanoTuples.NanoTuples.hemisphereJets_cff import setupHemisphereNtuplizerChains, HEMISPHERE_R0
chains = setupHemisphereNtuplizerChains(process, withScouting=False, runOnMC=True)
# chains['jets']: pat jets = two-hemisphere jets with the AK15 tagger and
#                 mass-regression discriminators embedded
# chains['moduleLabels']: all modules to run

# ---------------------------------------------------------
# DeepNtuplizer
process.load("DeepNTuples.Ntupler.DeepNtuplizer_cfi")
process.deepntuplizer.jets = chains['jets']
process.deepntuplizer.jetR = HEMISPHERE_R0
# SV <-> hemisphere-jet association: |deltaPhi(sv, thrust axis)| < pi/2
process.deepntuplizer.jetAxisMap = chains['axisMap']
process.deepntuplizer.jetPtMin = 50
process.deepntuplizer.bDiscriminators = chains['discriminators']
gm = chains['genMatches']
process.deepntuplizer.genJetsWithNuMatch = gm[0]
process.deepntuplizer.genJetsWithNuSoftDropMatch = gm[1]
process.deepntuplizer.genJetsNoNuMatch = gm[2]
process.deepntuplizer.genJetsNoNuSoftDropMatch = gm[3]

# determine sample type with inputFiles name
_inputfile = options.inputFiles[0]
process.deepntuplizer.isQCDSample = '/QCD_' in _inputfile
process.deepntuplizer.isTTBarSample = 'tott' in _inputfile.lower() or 'ttbar' in _inputfile.lower()
process.deepntuplizer.isHVV2DVarMassSample = '2DMesh' in _inputfile
process.deepntuplizer.isPythia = 'pythia' in _inputfile.lower()
process.deepntuplizer.isHerwig = 'herwig' in _inputfile.lower()
process.deepntuplizer.isMadGraph = 'madgraph' in _inputfile.lower()

process.deepntuplizer.isTrainSample = options.isTrainSample
process.deepntuplizer.addMET = options.addMET
process.deepntuplizer.addLowLevel = options.addLowLevel
process.deepntuplizer.isMDTagger = options.isMDTagger
process.deepntuplizer.keepAllEvents = options.keepAllEvents
process.deepntuplizer.adhocFixMode = options.adhocFixMode

#==============================================================================================================================#
process.p = cms.Path(process.deepntuplizer)
process.p.associate(patTask)
process.p.associate(cms.Task(*[getattr(process, m) for m in chains['moduleLabels']]))
