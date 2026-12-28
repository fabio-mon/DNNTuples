import FWCore.ParameterSet.Config as cms

# DeepNtuplizer for the transverse-thrust hemisphere jets (offline
# collection from packedPFCandidates with PUPPI weights). Analogous to
# DeepNtuplizerAK15Scout.py.
# The jets carry the tagger/regression scores of the AK15 models embedded as
# pat-jet b-discriminators.
#
# test command: cmsRun DeepNtuplizerHemisphereJetsScout.py maxEvents=100

from FWCore.ParameterSet.VarParsing import VarParsing
options = VarParsing('analysis')

options.outputFile = 'output.root'
options.inputFiles = '/store/mc/RunIII2024Summer24MiniAODv6/GluGluHHto4B_Par-c2-0p00-kl-1p00-kt-1p00_TuneCP5_13p6TeV_powheg-pythia8/MINIAODSIM/PowhegBugFix_150X_mcRun3_2024_realistic_v2-v2/2560000/99478421-94b2-4e9c-8bcd-76b0746a2748.root'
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

from NanoTuples.NanoTuples.hemisphereJets_cff import setupHemisphereNtuplizerChains
chains = setupHemisphereNtuplizerChains(process, withScouting=True, runOnMC=True, jetR=1.5)
# NOTE: jetR must be set to 1.5 here, because ScoutFatJetCompleteFiller reads the
# scouting value maps of the AK15-labelled modules only when jetR == 1.5
# chains['jets']: pat jets = two-hemisphere jets with the AK15 tagger and
#                 mass-regression discriminators embedded
# chains['moduleLabels']: all modules to run

# ---------------------------------------------------------
# scouting inclusive secondary vertices (ScoutingSV chain): same chain as
# customiseScoutingNanoAK4 in PhysicsTools/PatFromScouting/
# scoutingToMiniAODDerivedCollections_cff.py (the scoutingInclusiveCandidateSecondaryVertices
# collection, "ScoutingSV" table in the scouting NanoAOD production).
# The SVs are associated to the hemisphere jets with the same criterion as the
# offline slimmedSecondaryVertices: |deltaPhi(sv, thrust axis)| < pi/2, via the
# shared deepntuplizer.jetAxisMap (both SVFiller instances honour it).
from PhysicsTools.PatFromScouting.scoutingToMiniAOD_cff import (
    offlineSlimmedPrimaryVertices, offlineBeamSpot, scoutingTracks, packedPFCandidates,
)
process.scoutingPrimaryVerticesForNano = offlineSlimmedPrimaryVertices.clone()
process.scoutingBeamSpot = offlineBeamSpot.clone()
process.scoutingTracks = scoutingTracks.clone()
process.scoutingPackedPFCandidates = packedPFCandidates.clone(
    vertices=cms.InputTag("scoutingPrimaryVerticesForNano"),
    tracks=cms.InputTag("scoutingTracks"),
)

from RecoVertex.AdaptiveVertexFinder.inclusiveCandidateVertexFinder_cfi import inclusiveCandidateVertexFinder
from RecoVertex.AdaptiveVertexFinder.candidateVertexMerger_cfi import candidateVertexMerger
from RecoVertex.AdaptiveVertexFinder.candidateVertexArbitrator_cfi import candidateVertexArbitrator
process.scoutingInclusiveCandidateVertexFinder = inclusiveCandidateVertexFinder.clone(
    beamSpot=cms.InputTag("scoutingBeamSpot"),
    primaryVertices=cms.InputTag("scoutingPrimaryVerticesForNano"),
    tracks=cms.InputTag("scoutingPackedPFCandidates", "recoCands"),
    minHits=cms.uint32(8),
)
process.scoutingCandidateVertexMerger = candidateVertexMerger.clone(
    secondaryVertices=cms.InputTag("scoutingInclusiveCandidateVertexFinder"),
)
process.scoutingCandidateVertexArbitrator = candidateVertexArbitrator.clone(
    beamSpot=cms.InputTag("scoutingBeamSpot"),
    primaryVertices=cms.InputTag("scoutingPrimaryVerticesForNano"),
    tracks=cms.InputTag("scoutingPackedPFCandidates", "recoCands"),
    secondaryVertices=cms.InputTag("scoutingCandidateVertexMerger"),
)
process.scoutingInclusiveCandidateSecondaryVertices = candidateVertexMerger.clone(
    secondaryVertices=cms.InputTag("scoutingCandidateVertexArbitrator"),
    maxFraction=cms.double(0.2),
    minSignificance=cms.double(10.0),
)
process.scoutingDerivedSVTask = cms.Task(
    process.scoutingPrimaryVerticesForNano, process.scoutingBeamSpot,
    process.scoutingTracks, process.scoutingPackedPFCandidates,
    process.scoutingInclusiveCandidateVertexFinder, process.scoutingCandidateVertexMerger,
    process.scoutingCandidateVertexArbitrator, process.scoutingInclusiveCandidateSecondaryVertices,
)

# ---------------------------------------------------------
# DeepNtuplizer
process.load("DeepNTuples.Ntupler.DeepNtuplizer_cfi")
process.deepntuplizer.jets = chains['jets']
process.deepntuplizer.jetR = 1.5
# SV <-> hemisphere-jet association: |deltaPhi(sv, thrust axis)| < pi/2
process.deepntuplizer.jetAxisMap = chains['axisMap']
process.deepntuplizer.jetPtMin = 50
process.deepntuplizer.bDiscriminators = chains['discriminators']
gm = chains['genMatches']
process.deepntuplizer.genJetsWithNuMatch = gm[0]
process.deepntuplizer.genJetsWithNuSoftDropMatch = gm[1]
process.deepntuplizer.genJetsNoNuMatch = gm[2]
process.deepntuplizer.genJetsNoNuSoftDropMatch = gm[3]
# offline <-> scouting jet association; the scouting jets here are the
# hemisphere jets from scoutingPFCandidate, run under the
# scoutingHemisphereJetRecluster* module labels selected by scoutingJetType
process.deepntuplizer.scoutingJetMatch = chains['scoutMatch']
process.deepntuplizer.scoutingJetType = 'scoutingHemisphereJet'
# scouting inclusive SVs in scout_sv_* branches; matched to the matched scouting
# hemisphere jet with its own thrust-plane criterion, |deltaPhi(sv, axis)| < pi/2,
# exactly like the offline SVs above (whose axis comes from the offline jet)
process.deepntuplizer.scoutingSVs = 'scoutingInclusiveCandidateSecondaryVertices'
process.deepntuplizer.scoutingVertices = 'scoutingPrimaryVerticesForNano'
process.deepntuplizer.scoutingJetAxisMap = cms.InputTag('scoutingHemisphereJetRecluster', 'axis')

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
process.p.associate(process.scoutingDerivedSVTask)
process.p.associate(cms.Task(*[getattr(process, m) for m in chains['moduleLabels']]))
