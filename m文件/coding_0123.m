function [Phase1, Phase2, Phase3, Phase4] = coding_0123(phi1, phi2, phi3, phi4,num,flag1,flag_deg)
global Nx Ny

% 传进来的参数的phi都是对角矩阵
phi1 = diag(phi1);
phi2 = diag(phi2);
phi3 = diag(phi3);
phi4 = diag(phi4);

Phase1 = [];
Phase2 = [];
Phase3 = [];
Phase4 = [];
flag_deg = flag_deg * pi / 180;

%% ?
if flag1 == 1
    phi11 = mod(angle(phi1), 2 * pi);
    for i = 1 : Nx*Ny
        if (phi11(i)) < flag_deg + pi / 2
            Phase1 =[Phase1; 0];

        elseif  (phi11(i)) < flag_deg + pi
            Phase1 = [Phase1; 1];

        elseif (phi11(i)) < flag_deg + pi / 2 * 3
            Phase1 =[Phase1; 2];

        else
            Phase1 =[Phase1; 3];
        end
    end

    phi22=mod(angle(phi2), 2 * pi);
    for i = 1 : Nx*Ny
        if (phi22(i)) < flag_deg + pi / 2
            Phase2 =[Phase2; 0];

        elseif  (phi22(i)) < flag_deg + pi
            Phase2 =[Phase2; 1];

        elseif (phi22(i)) < flag_deg + pi / 2 * 3
            Phase2 =[Phase2; 2];

        else
            Phase2 =[Phase2; 3];
        end
    end

    phi33=mod(angle(phi3), 2 * pi);
    for i = 1 : Nx*Ny
        if (phi33(i)) < flag_deg + pi / 2
            Phase3 =[Phase3; 0];

        elseif  (phi33(i)) < flag_deg + pi
            Phase3 =[Phase3; 1];

        elseif (phi33(i)) < flag_deg + pi / 2 * 3
            Phase3 =[Phase3; 2];

        else
            Phase3 =[Phase3; 3];
        end
    end

    phi44=mod(angle(phi4), 2 * pi);
    for i = 1 : Nx*Ny
        if (phi44(i)) < flag_deg + pi / 2
            Phase4 =[Phase4; 0];

        elseif  (phi44(i)) < flag_deg + pi
            Phase4 = [Phase4; 1];

        elseif (phi44(i)) < flag_deg + pi / 2 * 3
            Phase4 =[Phase4; 2];

        else
            Phase4 =[Phase4; 3];
        end
    end
end
%%
    if flag1==2
        phi11=mod(angle(phi1),2*pi);
        for i = 1 : Nx*Ny
            if (phi11(i)) <flag_deg+pi/2
                Phase1 =[Phase1;1];
            elseif  (phi11(i)) < flag_deg+pi
                Phase1 = [Phase1;0];
            elseif (phi11(i)) < flag_deg+pi/2*3
                Phase1 =[Phase1;3];
            else
                Phase1 =[Phase1;2];
            end
        end
    
        phi22=mod(angle(phi2),2*pi);
        for i = 1 : Nx*Ny
            if (phi22(i)) < flag_deg+pi/2
                Phase2 =[Phase2; 1];
            elseif  (phi22(i)) < flag_deg+pi
                Phase2 =[Phase2; 0];
            elseif (phi22(i)) < flag_deg+pi/2*3
                Phase2 =[Phase2; 3];
            else
                Phase2 =[Phase2; 2];
            end
        end
    
        phi33=mod(angle(phi3),2*pi);
        for i = 1 : Nx*Ny
            if (phi33(i)) <flag_deg+pi/2
                Phase3 =[Phase3; 1];
            elseif  (phi11(i)) < flag_deg+pi
                Phase3 = [Phase3; 0];
            elseif (phi33(i)) < flag_deg+pi/2*3
                Phase3 =[Phase3; 3];
            else
                Phase3 =[Phase3; 2];
            end
        end
    
        phi44=mod(angle(phi4),2*pi);
        for i = 1 : Nx*Ny
            if (phi44(i)) <flag_deg+pi/2
                Phase4 =[Phase4; 1];
            elseif  (phi11(i)) < flag_deg+pi
                Phase4 = [Phase4; 0];
            elseif (phi44(i)) < flag_deg+pi/2*3
                Phase4 =[Phase4; 3];
            else
                Phase4 =[Phase4; 2];
            end
        end
    end
%% 
if num==1
    Phase1=rreshape(Phase1,Nx,Ny);
    Phase2=zeros(Nx,Ny);
    Phase3=zeros(Nx,Ny);
    Phase4=zeros(Nx,Ny);
elseif num==2
    Phase1=rreshape(Phase1,Nx,Ny);
    Phase2=rreshape(Phase2,Nx,Ny);
    Phase3=zeros(Nx,Ny);
    Phase4=zeros(Nx,Ny);
elseif num==3
    Phase1=rreshape(Phase1,Nx,Ny);
    Phase2=rreshape(Phase2,Nx,Ny);
    Phase3=rreshape(Phase3,Nx,Ny);
    Phase4=zeros(Nx,Ny);
elseif num==4
    Phase1=rreshape(Phase1,Nx,Ny);
    Phase2=rreshape(Phase2,Nx,Ny);
    Phase3=rreshape(Phase3,Nx,Ny);
    Phase4=rreshape(Phase4,Nx,Ny);
end

end

