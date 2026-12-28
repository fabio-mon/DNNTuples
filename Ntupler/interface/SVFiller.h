/*
 * SVFiller.h
 *
 *  Created on: May 24, 2017
 *      Author: hqu
 */

#ifndef NTUPLER_INTERFACE_SVFILLER_H_
#define NTUPLER_INTERFACE_SVFILLER_H_

#include "DataFormats/Candidate/interface/VertexCompositePtrCandidate.h"
#include "DeepNTuples/NtupleCommons/interface/NtupleBase.h"

namespace deepntuples {

class SVFiller: public NtupleBase {
public:
  SVFiller() : SVFiller("", 0.8) {}
  // svParam/vtxParam: cfg InputTag parameter names; override to fill from a
  // second SV collection with a distinct branch name prefix.
  // axisParam: cfg InputTag of the thrust-axis ValueMap used for the
  // |deltaPhi(sv, axis)| < pi/2 association; axisOnScoutJet takes the axis from
  // the matched scouting jet (its own map) instead of the row jet.
  SVFiller(std::string branchName, double jetR=0.8,
           std::string svParam="SVs", std::string vtxParam="vertices",
           std::string axisParam="jetAxisMap", bool axisOnScoutJet=false)
      : NtupleBase(branchName, jetR), svParam_(std::move(svParam)), vtxParam_(std::move(vtxParam)),
        axisParam_(std::move(axisParam)), axisOnScoutJet_(axisOnScoutJet) {}
  virtual ~SVFiller() {}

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
  std::string svParam_;
  std::string vtxParam_;
  std::string axisParam_;
  bool axisOnScoutJet_ = false;

  edm::EDGetTokenT<reco::VertexCollection> vtxToken_;
  edm::EDGetTokenT<reco::VertexCompositePtrCandidateCollection> svToken_;

  edm::Handle<reco::VertexCollection> vertices;
  edm::Handle<reco::VertexCompositePtrCandidateCollection> SVs;

  // optional thrust-axis map (thrust-hemisphere jets): SVs are then associated
  // by |deltaPhi(sv, axis)| < pi/2 instead of the deltaR cone
  edm::EDGetTokenT<edm::ValueMap<float>> jetAxisMapToken_;
  edm::Handle<edm::ValueMap<float>> jetAxisMap_;
  bool useJetAxisMap_ = false;

private:
  static Measurement1D vertexDxy(const reco::VertexCompositePtrCandidate &svcand, const reco::Vertex &pv);
  static Measurement1D vertexD3d(const reco::VertexCompositePtrCandidate &svcand, const reco::Vertex &pv);
  static float vertexDdotP(const reco::VertexCompositePtrCandidate &sv, const reco::Vertex &pv);

};

} /* namespace deepntuples */

#endif /* NTUPLER_INTERFACE_SVFILLER_H_ */
