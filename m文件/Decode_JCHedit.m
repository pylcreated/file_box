function phi = Decode_JCHedit(phase, flag1, flag_deg,Totalnum)
global Nx Ny
% Totalnum = Nx*Ny
% Totalnum
phase = rreshape(phase,Nx*Ny,1);
% Phase1 = [];
% Phase2 = [];
% Phase3 = [];
% Phase4 = [];
flag_deg = flag_deg * pi / 180;
if flag1 == 1
    for i = 1:1:length(phase)
        if phase(i) == 0
            phi(i) = 0;
        elseif phase(i) == 1
            phi(i) = pi/2;
        elseif phase(i) == 2
            phi(i) = pi;
        elseif phase(i) == 3
            phi(i) = 3*pi/2;
        end
    end
elseif flag1 == 2
     for i = 1:1:length(phase)
        if phase(i) == 1
            phi(i) = pi/2;
        elseif phase(i) == 0
            phi(i) = pi;
        elseif phase(i) == 3
            phi(i) = 3*pi/2;
        elseif phase(i) == 2
            phi(i) = 2*pi;
        end
     end   
end
phi   = exp(1j * phi);
end