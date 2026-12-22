import sys;sys.path.insert(0,'/home/claude/fig')
from fig import *
def lagman():
    M=Man(.95,.8);z=M.V[:,2];tr=1-.075*np.exp(-((z-1.085)/.085)**2);arm=M.W[:,[M.ix[q] for q in M.B if any(k in q for k in('arm','wrist','finger','metac'))]].sum(1);M.V[:,0]*=1-(1-tr)*(1-arm);M.V[:,1]=(M.V[:,1]+.01)*(1-(1-tr)*.8*(1-arm))-.01
    return M
