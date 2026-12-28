/*
 * ScoutFatJetCompleteFiller.h
 *
 *  Created on: Mar 2, 2025
 *      Author: colizz
 */

#ifndef NTUPLER_INTERFACE_SCOUTFATJETCOMPLETEFILLER_H_
#define NTUPLER_INTERFACE_SCOUTFATJETCOMPLETEFILLER_H_

#include "DataFormats/Common/interface/ValueMap.h"
#include "DeepNTuples/NtupleCommons/interface/NtupleBase.h"
#include "DeepNTuples/FatJetHelpers/interface/FatJetMatching.h"
 
namespace deepntuples {
 
class ScoutFatJetCompleteFiller: public NtupleBase {
public:
  ScoutFatJetCompleteFiller() : ScoutFatJetCompleteFiller("", 0.8) {}
  ScoutFatJetCompleteFiller(std::string branchName, double jetR=0.8) : NtupleBase(branchName, jetR) {}
  virtual ~ScoutFatJetCompleteFiller() {}
 
  // get input parameters from the cfg file
  virtual void readConfig(const edm::ParameterSet& iConfig, edm::ConsumesCollector && cc) override;
 
  // read event content or event setup for each event
  virtual void readEvent(const edm::Event& iEvent, const edm::EventSetup& iSetup) override;
 
protected:
  // declare the data branches (name, type, default values)
  virtual void book() override;
  // fill the branches
  virtual bool fill(const pat::Jet &jet, size_t jetidx, const JetHelper &jet_helper) override;
 
private:

  FatJetMatching fjmatch_;
  bool isHVV2DVarMassSample_ = false;
  bool isTrainSample_ = false;
  bool isMDTagger_ = true;

  // scouting jet family identifier (cfg "scoutingJetType"): one of
  //   "scoutingFatPFJet"      -> AK8 recluster          (stem scoutingFatPFJetRecluster)
  //   "scoutingFatPFJet15"    -> AK15 recluster         (stem scoutingFatPFJet15Recluster)
  //   "scoutingHemisphereJet" -> thrust-hemisphere jets (stem scoutingHemisphereJetRecluster)
  // selects the module-label family the aux value maps are keyed on and whether
  // GlobalParT scores are available (AK15 and hemisphere only).
  std::string scoutJetType_;
  std::string labelStem_;
  bool hasGlobalParT_ = false;

  // thrust-axis ValueMap of the scouting hemisphere-jet producer (cfg
  // "scoutingJetAxisMap"): scoutpfcand_phirel/deltaR are measured against the
  // thrust axis used for the hemisphere assignment
  edm::EDGetTokenT<edm::ValueMap<float>> scoutJetAxisMapToken_;
  edm::Handle<edm::ValueMap<float>> scoutJetAxisMap_;
  bool useJetAxisMap_ = false;

  bool debug_ = false;

  // value maps (for aux features of scouting jets and PF cands)
  std::map<std::string, edm::EDGetTokenT<edm::ValueMap<float>>> value_map_float_tokens_;
  std::map<std::string, edm::Handle<edm::ValueMap<float>>>      value_map_float_handles_;
  std::map<std::string, edm::EDGetTokenT<edm::ValueMap<int>>>   value_map_int_tokens_;
  std::map<std::string, edm::Handle<edm::ValueMap<int>>>        value_map_int_handles_;
  // value maps keyed on the scouting jet family modules; full names are
  // labelStem_ + suffix (see scoutJetType_ above)
  std::vector<std::string> value_map_jet_float_suffixes_ = {
    // jet tagging probabilities
    "ParticleNetJetTags:probQCDall",
    "ParticleNetJetTags:probHbb",
    "ParticleNetJetTags:probHcc",
    "ParticleNetJetTags:probHqq",
    // soft drop mass
    "SoftDropMass",
    // regressed mass
    "ParticleNetMassRegressionJetTags:mass",
    // substructure variables
    "EcfNbeta1:ecfN2",
    "EcfNbeta1:ecfN3",
    "Njettiness:tau1",
    "Njettiness:tau2",
    "Njettiness:tau3",
    "Njettiness:tau4",
  };
  // GlobalParT scores; only for the AK15 and hemisphere families
  std::vector<std::string> value_map_glopart_float_suffixes_ = {
    "GlobalParticleTransformerJetTags:probQCD",
    "GlobalParticleTransformerJetTags:probXbb",
    "GlobalParticleTransformerJetTags:probXcc",
    "GlobalParticleTransformerJetTags:probXqq",
    "GlobalParticleTransformerJetTags:massCorrResonance",
  };
  // scouting pf features (family-independent)
  std::vector<std::string> value_map_float_names_ = {
    "scoutingPFCandidate:normchi2",
    "scoutingPFCandidate:dz",
    "scoutingPFCandidate:dxy",
    "scoutingPFCandidate:dzsig",
    "scoutingPFCandidate:dxysig",
    "scoutingPFCandidate:trkPt",
    "scoutingPFCandidate:trkEta",
    "scoutingPFCandidate:trkPhi"
  };
  std::vector<std::string> value_map_int_names_ = {
    "scoutingPFCandidate:lostInnerHits",
    "scoutingPFCandidate:quality",
  };

  // gen particles (for gen matching)
  edm::EDGetTokenT<reco::GenParticleCollection> genParticlesToken_;
  edm::Handle<reco::GenParticleCollection> genParticlesHandle;


  // the following labels should syncronized with the ones in FatJetInfoFiller
  // (for scouting jets, we do jet matching again)
  std::vector<std::string> labelTop_ = {
    "bWcs", "bWqq", "bWc", "bWs", "bWq", "bWev", "bWmv", "bWtauev", "bWtaumv", "bWtauhv",
    "Wcs", "Wqq", "Wev", "Wmv", "Wtauev", "Wtaumv", "Wtauhv"};
  std::vector<std::string> labelW_ = {"cs", "qq", "ev", "mv", "tauev", "taumv", "tauhv"};
  std::vector<std::string> labelZ_ = {"bb", "cc", "ss", "qq"};
  std::vector<std::string> labelH2p_ = {
    "bb", "cc", "ss", "qq", "bc", "bs", "cs", "gg",
    "ee", "mm", "tauhtaue", "tauhtaum", "tauhtauh"};
  std::vector<std::string> labelHWW_ = {
    "cscs", "csqq", "qqqq",
    "csc", "css", "csq", "qqc", "qqs", "qqq",
    "csev", "qqev", "csmv", "qqmv", "cstauev", "qqtauev", "cstaumv", "qqtaumv", "cstauhv", "qqtauhv"};
  std::vector<std::string> labelHZZ_ = {
    "bbbb", "bbcc", "bbss", "bbqq", "cccc", "ccss", "ccqq", "ssss", "ssqq", "qqqq",
    "bbb", "bbc", "bbs", "bbq", "ccb", "ccc", "ccs", "ccq", "ssb", "ssc", "sss", "ssq", "qqb", "qqc", "qqs", "qqq",
    "bbee", "bbmm", "bbe", "bbm", "bee", "bmm", "bbtauhtaue", "bbtauhtaum", "bbtauhtauh", "btauhtaue", "btauhtaum", "btauhtauh", "ccee", "ccmm", "cce", "ccm", "cee", "cmm", "cctauhtaue", "cctauhtaum", "cctauhtauh", "ctauhtaue", "ctauhtaum", "ctauhtauh", "ssee", "ssmm", "sse", "ssm", "see", "smm", "sstauhtaue", "sstauhtaum", "sstauhtauh", "stauhtaue", "stauhtaum", "stauhtauh", "qqee", "qqmm", "qqe", "qqm", "qee", "qmm", "qqtauhtaue", "qqtauhtaum", "qqtauhtauh", "qtauhtaue", "qtauhtaum", "qtauhtauh"};
  std::vector<std::string> labelQCD_ = {"bb", "cc", "b", "c", "others"};
  std::vector<std::string> labelH2pExt_ = {
    "btaue", "btaum", "btauh", "aa", "x5", "x6", "x7", "x8", "x9", "x10",
    "x11", "x12", "x13", "x14", "x15", "x16", "x17", "x18", "x19", "x20",
    "x21", "x22", "x23", "x24", "x25", "x26", "x27", "x28", "x29", "x30"}; // reserve 30 places
  std::vector<std::string> labelHHVExt_ = {
    "aabb", "aacc", "aass", "aaqq", "aabc", "aacs", "aabq", "aacq", "aasq", "aagg", "aaee", "aamm", "aatauhtaue", "aatauhtaum", "aatauhtauh",
    "aab", "aac", "aas", "aaq", "aag", "aae", "aam", "aataue", "aataum", "aatauh",
    "abb", "acc", "ass", "aqq", "abc", "acs", "abq", "acq", "asq", "agg", "aee", "amm", "atauhtaue", "atauhtaum", "atauhtauh"};
  std::vector<std::string> labels_ = {};

};
 
} /* namespace deepntuples */
 
#endif /* NTUPLER_INTERFACE_SCOUTFATJETCOMPLETEFILLER_H_ */
 